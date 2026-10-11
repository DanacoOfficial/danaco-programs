#!/usr/bin/env python3
# skill: comfyui
# danaco-id: danaco-id-0954
# program: comfyui
# plik: scripts/przeplyw.py
"""Praca z przepływami ComfyUI przez REST i websocket: kontrola grafu przed wysłaniem, lista parametrów, kolejka wielu zadań z postępem, diagnoza dziennika serwera.

Użycie:
  przeplyw.py parametry GRAF.json
  przeplyw.py sprawdz GRAF.json [--port P] [--offline]
  przeplyw.py kolejka PLAN.jsonl --port P [--limit 3600] [--sucho] > receptury.jsonl
  przeplyw.py dziennik server.log

Wiersz PLAN.jsonl (JSON w jednej linii): {"graf": "sciezka.json", "ustaw": {"5.text": "opis", "7.width": 512}, "ziarno": 3,
  "obrazy": {"11.image": "podstawa.png", "12.image": "maska.png"}, "nazwa": "wariant-a"}
  "obrazy" kopiuje plik na serwer (POST /upload/image) i wpisuje jego nazwę w pole węzła; "ziarno" trafia do pierwszego KSampler.
Wynik kolejki: postęp i podsumowanie na stderr, na stdout po jednym wierszu receptury (JSON) na zadanie; pliki obrazów leżą w output/ katalogu zadania.
sprawdz: nieznany class_type, brak wymaganego wejścia, odwołanie do nieistniejącego węzła, wartość spoza listy modeli (z /object_info).
Kod wyjścia: 0 sukces, 1 błąd grafu, zadania albo wykryty problem, 2 błąd użycia.
"""
import argparse
import base64
import json
import os
import re
import socket
import struct
import sys
import time
import urllib.error
import urllib.request
import uuid

POLA_PARAMETROW = ("text", "prompt", "seed", "noise_seed", "steps", "cfg", "denoise", "width", "height", "megapixels", "scale_by",
                   "expand", "image", "filename_prefix", "unet_name", "ckpt_name", "model_name", "lora_name", "strength_model", "shift")

WZORCE_DZIENNIKA = (
    (r"PermissionError.*(temp|output|input|user)", "serwer uruchomiony bez nakładki lub bez COMFYUI_KATALOG: użyj bin/comfyui i ścieżki bezwzględnej katalogu zadania"),
    (r"Failed to initialize database", "brak zapisu w user/ katalogu zadania albo COMFYUI_KATALOG niewskazane"),
    (r"Can't find mmproj", "enkoder Qwen2.5-VL bez pliku mmproj o pasującej nazwie obok: dowiąż oba pliki do jednego katalogu pod nazwami Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf i Qwen2.5-VL-7B-Instruct-mmproj-F16.gguf (references/edycja-qwen.md)"),
    (r"Value not in list", "nazwa modelu spoza listy: sprawdź GET /models/TYP; modele z modele/obraz/powiekszanie i LoRA wymagają --extra-model-paths-config"),
    (r"Prompt outputs failed validation|Required input is missing|node_errors", "graf nie przeszedł walidacji: uruchom przeplyw.py sprawdz GRAF.json"),
    (r"Cannot execute because a node is missing the class_type|missing_node_type|does not exist", "węzeł z nieistniejącej klasy (inna wersja ComfyUI lub brak własnego węzła): wezel KLASA, wybierz węzeł rdzenia"),
    (r"not enough memory|DefaultCPUAllocator|Killed|std::bad_alloc|OutOfMemory", "brak pamięci: mniejszy rozmiar, jeden serwer naraz, mniejszy model; sprawdź wolną pamięć przed startem"),
    (r"mat1 and mat2 shapes|size mismatch|shape .* is invalid|Sizes of tensors must match", "niezgodne wymiary: rozmiar obrazu niepodzielny przez 16 albo zły enkoder/VAE dla modelu"),
    (r"Address already in use|address already in use", "port zajęty: wybierz inny port z puli zadania"),
    (r"invalid load key|header too large|Unexpected end of data|Error\(s\) in loading state_dict", "uszkodzony lub niezgodny plik modelu (zły typ, niepełne pobranie)"),
    (r"Exception during processing|Traceback", "wyjątek w węźle: przeczytaj ostatnią linię śladu poniżej"),
)


def api(port, sciezka, dane=None, czas=30):
    zadanie = urllib.request.Request(f"http://127.0.0.1:{port}{sciezka}",
                                     data=json.dumps(dane).encode() if dane is not None else None,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(zadanie, timeout=czas) as odpowiedz:
            return json.loads(odpowiedz.read() or b"{}")
    except urllib.error.HTTPError as blad:
        if blad.code != 400:
            raise
        return json.loads(blad.read() or b"{}")


def wczytaj_graf(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        dane = json.load(plik)
    graf = dane.get("prompt", dane)
    return {k: w for k, w in graf.items() if not k.startswith("_")}


def parametry(argumenty):
    for id_wezla, wezel in sorted(wczytaj_graf(argumenty.graf).items(), key=lambda p: int(p[0]) if p[0].isdigit() else 0):
        for pole, wartosc in wezel["inputs"].items():
            if pole in POLA_PARAMETROW and not isinstance(wartosc, list):
                print(f"{id_wezla}.{pole}\t{wezel['class_type']}\t{json.dumps(wartosc, ensure_ascii=False)[:90]}")


def sprawdz(argumenty):
    graf = wczytaj_graf(argumenty.graf)
    problemy = []
    informacje = {}
    if not argumenty.offline:
        for klasa in sorted({w["class_type"] for w in graf.values()}):
            odpowiedz = api(argumenty.port, f"/object_info/{klasa}")
            if klasa in odpowiedz:
                informacje[klasa] = odpowiedz[klasa]["input"]
            else:
                problemy.append(f"klasa {klasa}: nie istnieje w tym serwerze")
    for id_wezla, wezel in graf.items():
        for pole, wartosc in wezel["inputs"].items():
            if isinstance(wartosc, list) and len(wartosc) == 2 and wartosc[0] not in graf:
                problemy.append(f"węzeł {id_wezla}.{pole}: odwołanie do nieistniejącego węzła {wartosc[0]}")
        wejscia = informacje.get(wezel["class_type"])
        if not wejscia:
            continue
        for pole, opis in wejscia.get("required", {}).items():
            if pole not in wezel["inputs"]:
                problemy.append(f"węzeł {id_wezla} ({wezel['class_type']}): brak wymaganego wejścia {pole}")
        for grupa in ("required", "optional"):
            for pole, opis in wejscia.get(grupa, {}).items():
                wartosc = wezel["inputs"].get(pole)
                lista = opis[0] if isinstance(opis[0], list) else (opis[1].get("options") if len(opis) > 1 and isinstance(opis[1], dict) else None)
                wgrywane = len(opis) > 1 and isinstance(opis[1], dict) and opis[1].get("image_upload")
                if not wgrywane and lista is not None and wartosc is not None and not isinstance(wartosc, list) and wartosc not in lista:
                    problemy.append(f"węzeł {id_wezla}.{pole}: wartość {wartosc!r} spoza listy ({len(lista)} pozycji, np. {lista[:3]})")
    for linia in problemy:
        print("PROBLEM:", linia)
    print(f"sprawdzono {len(graf)} węzłów, problemów: {len(problemy)}")
    return 1 if problemy else 0


def wgraj_obraz(port, sciezka):
    nazwa = os.path.basename(sciezka)
    granica = uuid.uuid4().hex
    with open(sciezka, "rb") as plik:
        zawartosc = plik.read()
    czesci = [f'--{granica}\r\nContent-Disposition: form-data; name="image"; filename="{nazwa}"\r\nContent-Type: image/png\r\n\r\n'.encode(),
              zawartosc, f'\r\n--{granica}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{granica}--\r\n'.encode()]
    zadanie = urllib.request.Request(f"http://127.0.0.1:{port}/upload/image", data=b"".join(czesci),
                                     headers={"Content-Type": f"multipart/form-data; boundary={granica}"})
    with urllib.request.urlopen(zadanie, timeout=60) as odpowiedz:
        return json.loads(odpowiedz.read())["name"]


class Websocket:
    """Minimalny klient websocket (RFC 6455) do odbioru zdarzeń ComfyUI; ramki tekstowe zwraca jako JSON."""

    def __init__(self, port, sciezka):
        self.gniazdo = socket.create_connection(("127.0.0.1", port), timeout=10)
        klucz = base64.b64encode(os.urandom(16)).decode()
        self.gniazdo.sendall((f"GET {sciezka} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                              f"Sec-WebSocket-Key: {klucz}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        naglowek = b""
        while b"\r\n\r\n" not in naglowek:
            kawalek = self.gniazdo.recv(1)
            if not kawalek:
                raise OSError("serwer zamknął połączenie przy uzgadnianiu websocket")
            naglowek += kawalek
        if b" 101 " not in naglowek.split(b"\r\n")[0]:
            raise OSError("websocket odrzucony: " + naglowek.split(b"\r\n")[0].decode(errors="replace"))

    def _czytaj(self, ile):
        dane = b""
        while len(dane) < ile:
            kawalek = self.gniazdo.recv(ile - len(dane))
            if not kawalek:
                raise OSError("połączenie websocket zamknięte")
            dane += kawalek
        return dane

    def odbierz(self, czas):
        """Zwraca słownik zdarzenia, None dla ramki binarnej (podgląd) albo wyrzuca socket.timeout po czasie."""
        self.gniazdo.settimeout(czas)
        bajt1, bajt2 = self._czytaj(2)
        opkod, dlugosc = bajt1 & 15, bajt2 & 127
        if dlugosc == 126:
            dlugosc = struct.unpack(">H", self._czytaj(2))[0]
        elif dlugosc == 127:
            dlugosc = struct.unpack(">Q", self._czytaj(8))[0]
        tresc = self._czytaj(dlugosc)
        if opkod == 8:
            raise OSError("serwer zamknął websocket")
        if opkod == 9:
            maska = os.urandom(4)
            self.gniazdo.sendall(bytes([0x8A, 0x80 | len(tresc)]) + maska + bytes(b ^ maska[i % 4] for i, b in enumerate(tresc)))
            return None
        return json.loads(tresc) if opkod == 1 else None

    def zamknij(self):
        self.gniazdo.close()


def przygotuj_zadanie(wiersz, port, sucho):
    graf = wczytaj_graf(wiersz["graf"])
    for klucz, wartosc in (wiersz.get("ustaw") or {}).items():
        id_wezla, _, pole = klucz.partition(".")
        if id_wezla not in graf:
            sys.exit(f"BŁĄD: graf {wiersz['graf']} nie ma węzła {id_wezla}")
        graf[id_wezla]["inputs"][pole] = wartosc
    for klucz, sciezka in (wiersz.get("obrazy") or {}).items():
        id_wezla, _, pole = klucz.partition(".")
        graf[id_wezla]["inputs"][pole] = os.path.basename(sciezka) if sucho else wgraj_obraz(port, sciezka)
    if wiersz.get("ziarno") is not None:
        probnik = next((w for w in graf.values() if w["class_type"].startswith("KSampler")), None)
        if probnik:
            probnik["inputs"]["seed"] = wiersz["ziarno"]
    if wiersz.get("nazwa"):
        for wezel in graf.values():
            if wezel["class_type"] == "SaveImage":
                wezel["inputs"]["filename_prefix"] = wiersz["nazwa"]
    return graf


def kolejka(argumenty):
    with open(argumenty.plan, encoding="utf-8") as plik:
        wiersze = [json.loads(linia) for linia in plik if linia.strip() and not linia.startswith("#")]
    if argumenty.sucho:
        for numer, wiersz in enumerate(wiersze, 1):
            graf = przygotuj_zadanie(wiersz, argumenty.port, True)
            print(f"{numer}\t{wiersz.get('nazwa', '-')}\twęzłów {len(graf)}\tustaw {json.dumps(wiersz.get('ustaw', {}), ensure_ascii=False)[:100]}\tziarno {wiersz.get('ziarno', '-')}")
        print(f"plan: {len(wiersze)} zadań")
        return 0
    id_klienta = uuid.uuid4().hex
    ws = Websocket(argumenty.port, f"/ws?clientId={id_klienta}")
    zadania = {}
    poczatek = time.time()
    for numer, wiersz in enumerate(wiersze, 1):
        graf = przygotuj_zadanie(wiersz, argumenty.port, False)
        odpowiedz = api(argumenty.port, "/prompt", {"prompt": graf, "client_id": id_klienta})
        if odpowiedz.get("node_errors") or odpowiedz.get("error"):
            print(f"{numer}\t{wiersz.get('nazwa', '-')}\tBŁĄD node_errors: {json.dumps(odpowiedz.get('node_errors') or odpowiedz['error'], ensure_ascii=False)[:400]}", file=sys.stderr)
            zadania[f"bledne{numer}"] = {"numer": numer, "wiersz": wiersz, "graf": graf, "stan": "odrzucone"}
            continue
        zadania[odpowiedz["prompt_id"]] = {"numer": numer, "wiersz": wiersz, "graf": graf, "stan": "w kolejce", "start": time.time()}
        print(f"{numer}\t{wiersz.get('nazwa', '-')}\twysłane, prompt_id {odpowiedz['prompt_id'][:8]}, kolejka: pozycja {odpowiedz.get('number')}", file=sys.stderr)
    otwarte = {i for i, z in zadania.items() if z["stan"] == "w kolejce"}
    ostatni_postep = {}
    while otwarte:
        if time.time() - poczatek > argumenty.limit:
            print(f"BŁĄD: limit {argumenty.limit} s, nieukończone: {sorted(zadania[i]['numer'] for i in otwarte)}", file=sys.stderr)
            break
        try:
            zdarzenie = ws.odbierz(5)
        except socket.timeout:
            zdarzenie = None
        if zdarzenie and zdarzenie.get("type") == "progress":
            dane = zdarzenie["data"]
            klucz = (dane.get("prompt_id"), dane.get("value"))
            if klucz not in ostatni_postep and dane.get("prompt_id") in zadania:
                ostatni_postep[klucz] = 1
                print(f"  zadanie {zadania[dane['prompt_id']]['numer']}: krok {dane['value']}/{dane['max']} ({time.time() - poczatek:.0f} s)", file=sys.stderr, flush=True)
        for id_zadania in list(otwarte):
            historia = api(argumenty.port, f"/history/{id_zadania}").get(id_zadania)
            status = (historia or {}).get("status", {}).get("status_str")
            if not status:
                continue
            zadanie = zadania[id_zadania]
            zadanie["stan"] = status
            zadanie["sekundy"] = round(time.time() - zadanie["start"])
            zadanie["pliki"] = [o["filename"] for w in historia.get("outputs", {}).values() for o in w.get("images", []) if o.get("type") == "output"]
            if status != "success":
                zadanie["blad"] = next((m[1].get("exception_message", "")[:300] for m in historia["status"].get("messages", []) if m[0] == "execution_error"), "")
            otwarte.discard(id_zadania)
            print(f"{zadanie['numer']}\t{zadanie['wiersz'].get('nazwa', '-')}\t{status}\t{zadanie['sekundy']} s\t{zadanie['pliki']}", file=sys.stderr, flush=True)
    ws.zamknij()
    niepowodzenia = [z for z in zadania.values() if z["stan"] != "success"]
    for zadanie in zadania.values():
        print(json.dumps({"nazwa": zadanie["wiersz"].get("nazwa"), "stan": zadanie["stan"], "sekundy": zadanie.get("sekundy"),
                          "pliki": zadanie.get("pliki", []), "blad": zadanie.get("blad"), "graf": zadanie["graf"]}, ensure_ascii=False))
    print(f"gotowe: {len(zadania) - len(niepowodzenia)} z {len(zadania)}", file=sys.stderr)
    return 1 if niepowodzenia else 0


def dziennik(argumenty):
    with open(argumenty.log, encoding="utf-8", errors="replace") as plik:
        linie = plik.read().splitlines()
    znalezione = 0
    for wzorzec, podpowiedz in WZORCE_DZIENNIKA:
        trafienia = [i for i, linia in enumerate(linie) if re.search(wzorzec, linia, re.IGNORECASE)]
        if trafienia:
            znalezione += 1
            print(f"- linia {trafienia[-1] + 1}: {linie[trafienia[-1]].strip()[:140]}\n  przyczyna i naprawa: {podpowiedz}")
    ostatni_slad = [i for i, linia in enumerate(linie) if linia.startswith("Traceback")]
    if ostatni_slad:
        koniec = next((linia for linia in linie[ostatni_slad[-1]:] if re.match(r"^\w[\w.]*(Error|Exception)\b", linia)), None)
        if koniec:
            print(f"- ostatni wyjątek: {koniec[:200]}")
    if not znalezione and not ostatni_slad:
        print("dziennik bez znanych wzorców błędu")
    return 1 if znalezione or ostatni_slad else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    podkomendy = parser.add_subparsers(dest="polecenie", required=True)
    p = podkomendy.add_parser("parametry")
    p.add_argument("graf")
    p = podkomendy.add_parser("sprawdz")
    p.add_argument("graf")
    p.add_argument("--port", type=int, default=20418)
    p.add_argument("--offline", action="store_true")
    p = podkomendy.add_parser("kolejka")
    p.add_argument("plan")
    p.add_argument("--port", type=int, default=20418)
    p.add_argument("--limit", type=int, default=3600)
    p.add_argument("--sucho", action="store_true")
    p = podkomendy.add_parser("dziennik")
    p.add_argument("log")
    argumenty = parser.parse_args()
    kod = {"parametry": lambda a: parametry(a) or 0, "sprawdz": sprawdz, "kolejka": kolejka, "dziennik": dziennik}[argumenty.polecenie](argumenty)
    sys.exit(kod)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `comfyui` · danaco-id-0954 · plik `scripts/przeplyw.py`
