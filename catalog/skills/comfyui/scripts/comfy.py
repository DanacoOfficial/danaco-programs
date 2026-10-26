#!/usr/bin/env python3
# skill: comfyui
# danaco-id: danaco-id-0954
# program: comfyui
# plik: scripts/comfy.py
"""Klient ComfyUI do pracy wsadowej bez przeglądarki: serwer z limitem wątków, graf z podmianą parametrów, serie ziaren.

Użycie:
  comfy.py start KATALOG [--port 19070] [--watki 8] [--modele-dodatkowe extra-model-paths.yaml]
  comfy.py uruchom GRAF.json [--port 19070] [--ustaw ID.pole=wartość]... [--ziarna 1,2,3] [--wejscie plik.png]
                             [--katalog-serwera KATALOG] [--limit 1800] [--receptura PLIK] [--sucho]
  comfy.py stop KATALOG
  comfy.py modele [TYP] [--port 19070]
  comfy.py wezel KLASA [--port 19070]

--ustaw ID.pole=wartość: podmiana wejścia węzła (liczby rozpoznawane automatycznie), można wiele razy.
--ziarna 1,2,3: ta sama praca dla kilku ziaren; plik wynikowy dostaje przyrostek _sZIARNO.
--sucho: wypisuje graf po podmianach i kończy, bez serwera.
--receptura: dopisuje wiersz JSON (prompt, ziarno, rozmiar, graf, czas, pliki) do wskazanego pliku.
Kod wyjścia: 0 sukces, 1 błąd zadania lub konfiguracji grafu, 2 błąd użycia.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

NAKLADKA = "/danaco-nexus/danaco-programs/bin/comfyui"
WATKI_ZMIENNE = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")


def api(port, sciezka, dane=None, czas=30):
    zadanie = urllib.request.Request(
        f"http://127.0.0.1:{port}{sciezka}",
        data=json.dumps(dane).encode() if dane is not None else None,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(zadanie, timeout=czas) as odpowiedz:
            return json.loads(odpowiedz.read() or b"{}")
    except urllib.error.HTTPError as blad:
        # Serwer odpowiada kodem 400 z opisem błędu w treści, gdy graf nie przechodzi walidacji (zła nazwa modelu, brak wejścia).
        if blad.code != 400:
            raise
        return json.loads(blad.read() or b"{}")


def wczytaj_graf(sciezka):
    """Czyta graf z pliku; pola o nazwach zaczynających się od podkreślnika to opisy paczki i są pomijane."""
    with open(sciezka, encoding="utf-8") as plik:
        dane = json.load(plik)
    graf = dane.get("prompt", dane)
    return {klucz: wezel for klucz, wezel in graf.items() if not klucz.startswith("_")}


def wartosc(tekst):
    for typ in (int, float):
        try:
            return typ(tekst)
        except ValueError:
            pass
    return tekst


def zastosuj(graf, ustawienia):
    for ustawienie in ustawienia or []:
        klucz, _, tekst = ustawienie.partition("=")
        id_wezla, _, pole = klucz.partition(".")
        if id_wezla not in graf:
            sys.exit(f"BŁĄD: graf nie ma węzła {id_wezla}")
        graf[id_wezla]["inputs"][pole] = wartosc(tekst)


def start(argumenty):
    katalog = os.path.abspath(argumenty.katalog)
    for podkatalog in ("output", "temp", "input", "user"):
        os.makedirs(os.path.join(katalog, podkatalog), exist_ok=True)
    srodowisko = dict(os.environ)
    for zmienna in WATKI_ZMIENNE:
        srodowisko[zmienna] = str(argumenty.watki)
    srodowisko["COMFYUI_KATALOG"] = katalog
    dodatkowe = ["--extra-model-paths-config", os.path.abspath(argumenty.modele_dodatkowe)] if argumenty.modele_dodatkowe else []
    with open(os.path.join(katalog, "server.log"), "w", encoding="utf-8") as dziennik:
        proces = subprocess.Popen(
            ["nice", "-n", "19", NAKLADKA, "--port", str(argumenty.port), *dodatkowe],
            cwd=katalog, env=srodowisko, stdout=dziennik, stderr=subprocess.STDOUT, start_new_session=True,
        )
    with open(os.path.join(katalog, "server.pid"), "w", encoding="utf-8") as plik:
        plik.write(str(proces.pid))
    with open(os.path.join(katalog, "serwer.json"), "w", encoding="utf-8") as plik:
        json.dump({"port": argumenty.port, "katalog": katalog}, plik)
    poczatek = time.time()
    while time.time() - poczatek < 240:
        try:
            stan = api(argumenty.port, "/system_stats", czas=3)["system"]
            print(f"gotowy po {time.time() - poczatek:.0f} s, PID {proces.pid}, ComfyUI {stan['comfyui_version']}, "
                  f"wątki {argumenty.watki}, RAM wolny {stan['ram_free'] / 2**30:.0f} GB")
            return
        except OSError:
            if proces.poll() is not None:
                sys.exit(f"BŁĄD: serwer zakończył się, log: {katalog}/server.log")
            time.sleep(2)
    sys.exit("BŁĄD: serwer nie odpowiedział w 240 s")


def stop(argumenty):
    with open(os.path.join(argumenty.katalog, "server.pid"), encoding="utf-8") as plik:
        pid = int(plik.read())
    try:
        os.killpg(pid, 15)
    except ProcessLookupError:
        pass
    print(f"zatrzymano PID {pid}")


def katalog_serwera(argumenty):
    kandydaci = [os.path.dirname(os.path.abspath(argumenty.graf)), os.getcwd()]
    for katalog in kandydaci:
        sciezka = os.path.join(katalog, "serwer.json")
        if os.path.exists(sciezka):
            with open(sciezka, encoding="utf-8") as plik:
                return json.load(plik)["katalog"]
    return argumenty.katalog_serwera


def tekst_promptu(graf):
    for wezel in graf.values():
        if wezel["class_type"] == "CLIPTextEncode" and isinstance(wezel["inputs"].get("text"), str):
            return wezel["inputs"]["text"]
    return ""


def czekaj(port, id_zadania, limit, poczatek):
    while True:
        historia = api(port, f"/history/{id_zadania}")
        status = historia.get(id_zadania, {}).get("status", {}).get("status_str")
        if status:
            return historia[id_zadania], status
        if time.time() - poczatek > limit:
            sys.exit(f"BŁĄD: przekroczony limit {limit} s (zadanie {id_zadania} nadal w kolejce lub renderze)")
        time.sleep(3)


def wykonaj_zadanie(port, graf, limit):
    """Wysyła graf, czeka na koniec i zwraca (status, pliki, sekundy, wynik); node_errors przerywa od razu."""
    poczatek = time.time()
    odpowiedz = api(port, "/prompt", {"prompt": graf})
    if odpowiedz.get("node_errors") or odpowiedz.get("error"):
        opis = odpowiedz.get("node_errors") or odpowiedz["error"]
        sys.exit("BŁĄD node_errors: " + json.dumps(opis, ensure_ascii=False)[:800])
    wynik, status = czekaj(port, odpowiedz["prompt_id"], limit, poczatek)
    pliki = [obraz["filename"] for wyjscie in wynik.get("outputs", {}).values() for obraz in wyjscie.get("images", [])]
    return status, pliki, time.time() - poczatek, wynik


def zapisz_recepture(sciezka, graf, ziarno, status, sekundy, pliki):
    probki = next((w["inputs"] for w in graf.values() if w["class_type"].startswith("KSampler")), {})
    rozmiar = next((w["inputs"] for w in graf.values() if "width" in w["inputs"]), {})
    wiersz = {"prompt": tekst_promptu(graf), "ziarno": ziarno or probki.get("seed"), "kroki": probki.get("steps"),
              "denoise": probki.get("denoise"), "szerokosc": rozmiar.get("width"), "wysokosc": rozmiar.get("height"),
              "status": status, "sekundy": round(sekundy), "pliki": pliki, "graf": graf}
    with open(sciezka, "a", encoding="utf-8") as plik:
        plik.write(json.dumps(wiersz, ensure_ascii=False) + "\n")


def uruchom(argumenty):
    graf = wczytaj_graf(argumenty.graf)
    zastosuj(graf, argumenty.ustaw)
    if argumenty.wejscie and not argumenty.sucho:
        katalog = katalog_serwera(argumenty)
        if not katalog:
            sys.exit("BŁĄD: podaj --katalog-serwera (katalog z input/) dla --wejscie")
        nazwa = os.path.basename(argumenty.wejscie)
        shutil.copy(argumenty.wejscie, os.path.join(katalog, "input", nazwa))
        for wezel in graf.values():
            if wezel["class_type"] == "LoadImage":
                wezel["inputs"]["image"] = nazwa
    probki = next((i for i, w in graf.items() if w["class_type"].startswith("KSampler")), None)
    ziarna = [int(z) for z in argumenty.ziarna.split(",")] if argumenty.ziarna else [None]
    for ziarno in ziarna:
        if ziarno is not None and probki:
            graf[probki]["inputs"]["seed"] = ziarno
            for wezel in graf.values():
                if wezel["class_type"] == "SaveImage":
                    prefiks = re.sub(r"_s\d+$", "", wezel["inputs"]["filename_prefix"])
                    wezel["inputs"]["filename_prefix"] = f"{prefiks}_s{ziarno}"
        if argumenty.sucho:
            print(json.dumps(graf, ensure_ascii=False, indent=1))
            continue
        status, pliki, sekundy, wynik = wykonaj_zadanie(argumenty.port, graf, argumenty.limit)
        opis_ziarna = f"ziarno {ziarno}: " if ziarno is not None else ""
        print(f"{opis_ziarna}status {status}, {sekundy:.0f} s, pliki: {pliki}")
        if argumenty.receptura:
            zapisz_recepture(argumenty.receptura, graf, ziarno, status, sekundy, pliki)
        if status != "success":
            for komunikat in wynik["status"].get("messages", []):
                if komunikat[0] == "execution_error":
                    print("  błąd:", komunikat[1].get("exception_message", "")[:300])
            sys.exit(1)


def wypisz_wezel(argumenty):
    wejscia = api(argumenty.port, f"/object_info/{argumenty.klasa}")[argumenty.klasa]["input"]
    for grupa in ("required", "optional"):
        for nazwa, opis in wejscia.get(grupa, {}).items():
            typ = opis[0] if isinstance(opis[0], str) else f"wybór({len(opis[0])}): {opis[0][:6]}"
            ustawienia = json.dumps(opis[1], ensure_ascii=False)[:80] if len(opis) > 1 else ""
            print(f"{grupa[:3]} {nazwa:22s} {typ} {ustawienia}")


def zbuduj_parser():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    podkomendy = parser.add_subparsers(dest="polecenie", required=True)
    p = podkomendy.add_parser("start")
    p.add_argument("katalog")
    p.add_argument("--port", type=int, default=19070)
    p.add_argument("--watki", type=int, default=8)
    p.add_argument("--modele-dodatkowe")
    p = podkomendy.add_parser("stop")
    p.add_argument("katalog")
    p = podkomendy.add_parser("uruchom")
    p.add_argument("graf")
    p.add_argument("--port", type=int, default=19070)
    p.add_argument("--ustaw", action="append")
    p.add_argument("--ziarna")
    p.add_argument("--wejscie")
    p.add_argument("--katalog-serwera")
    p.add_argument("--limit", type=int, default=1800)
    p.add_argument("--receptura")
    p.add_argument("--sucho", action="store_true")
    p = podkomendy.add_parser("modele")
    p.add_argument("typ", nargs="?")
    p.add_argument("--port", type=int, default=19070)
    p = podkomendy.add_parser("wezel")
    p.add_argument("klasa")
    p.add_argument("--port", type=int, default=19070)
    return parser


def main():
    argumenty = zbuduj_parser().parse_args()
    if argumenty.polecenie == "start":
        start(argumenty)
    elif argumenty.polecenie == "stop":
        stop(argumenty)
    elif argumenty.polecenie == "uruchom":
        uruchom(argumenty)
    elif argumenty.polecenie == "modele":
        sciezka = f"/models/{argumenty.typ}" if argumenty.typ else "/models"
        print(json.dumps(api(argumenty.port, sciezka), ensure_ascii=False))
    else:
        wypisz_wezel(argumenty)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `comfyui` · danaco-id-0954 · plik `scripts/comfy.py`
