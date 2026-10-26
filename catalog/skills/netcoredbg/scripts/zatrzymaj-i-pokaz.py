#!/usr/bin/env python3
# skill: netcoredbg
# danaco-id: danaco-id-0793
# program: netcoredbg
# plik: scripts/zatrzymaj-i-pokaz.py
"""Uruchamia program .NET pod netcoredbg, zatrzymuje go na pułapce i wypisuje stos oraz zmienne ramki.

Użycie: zatrzymaj-i-pokaz.py APPHOST PLIK.cs:WIERSZ [--protokol mi|dap] [--limit SEKUNDY]
APPHOST to plik wykonywalny obok .dll (nie sam .dll). Kody wyjścia: 0 zatrzymano na pułapce,
1 pułapka nie została osiągnięta w limicie czasu, 2 błąd użycia.
"""
import argparse
import json
import os
import queue
import subprocess
import sys
import threading
import time


class Rozmowa:
    """Wspólna obsługa procesu debuggera: wątek czytający i kolejka wiadomości."""

    def __init__(self, tryb):
        self.proces = subprocess.Popen(["netcoredbg", f"--interpreter={tryb}"], stdin=subprocess.PIPE,
                                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.kolejka = queue.Queue()
        threading.Thread(target=self._czytaj_dap if tryb == "vscode" else self._czytaj_mi, daemon=True).start()

    def _czytaj_mi(self):
        for linia in iter(self.proces.stdout.readline, b""):
            self.kolejka.put(linia.decode("utf-8", "replace").rstrip("\n"))

    def _czytaj_dap(self):
        wejscie = self.proces.stdout
        while True:
            naglowek = b""
            while not naglowek.endswith(b"\r\n\r\n"):
                znak = wejscie.read(1)
                if not znak:
                    return
                naglowek += znak
            dlugosc = int([w.split(b":")[1] for w in naglowek.split(b"\r\n") if w.lower().startswith(b"content-length")][0])
            self.kolejka.put(json.loads(wejscie.read(dlugosc)))

    def czekaj(self, warunek, limit):
        koniec = time.time() + limit
        while time.time() < koniec:
            try:
                wiadomosc = self.kolejka.get(timeout=0.3)
            except queue.Empty:
                continue
            if warunek(wiadomosc):
                return wiadomosc
        raise TimeoutError("brak oczekiwanej wiadomości w limicie czasu")

    def zamknij(self):
        self.proces.terminate()


def przebieg_mi(apphost, plik, wiersz, limit):
    r = Rozmowa("mi")
    wysli = lambda tekst: (r.proces.stdin.write((tekst + "\n").encode()), r.proces.stdin.flush())
    koniec_wyniku = lambda l: l.startswith("^done") or l.startswith("^error")
    r.czekaj(lambda l: l.strip() == "(gdb)", 10)
    wysli(f"-file-exec-and-symbols {apphost}")
    r.czekaj(koniec_wyniku, limit)
    wysli(f"-break-insert {os.path.basename(plik)}:{wiersz}")
    r.czekaj(koniec_wyniku, limit)
    wysli("-exec-run")
    while True:
        zatrzymanie = r.czekaj(lambda l: l.startswith("*stopped"), limit)
        if 'reason="breakpoint-hit"' in zatrzymanie:
            break
        wysli("-exec-continue")
    wysli("-stack-list-frames")
    ramki = r.czekaj(koniec_wyniku, limit)
    wysli("-stack-list-variables 1")
    zmienne = r.czekaj(koniec_wyniku, limit)
    wysli("-gdb-exit")
    r.zamknij()
    return ramki, zmienne


def przebieg_dap(apphost, plik, wiersz, limit):
    r = Rozmowa("vscode")
    licznik = [0]

    def wyslij(polecenie, argumenty):
        licznik[0] += 1
        dane = json.dumps({"seq": licznik[0], "type": "request", "command": polecenie, "arguments": argumenty}).encode()
        r.proces.stdin.write(b"Content-Length: %d\r\n\r\n" % len(dane) + dane)
        r.proces.stdin.flush()
        return licznik[0]

    def pytaj(polecenie, argumenty):
        numer = wyslij(polecenie, argumenty)
        return r.czekaj(lambda m: m.get("type") == "response" and m.get("request_seq") == numer, limit)["body"]

    pytaj("initialize", {"clientID": "agent", "adapterID": "netcoredbg", "linesStartAt1": True, "pathFormat": "path"})
    wyslij("launch", {"program": apphost, "stopAtEntry": False})
    r.czekaj(lambda m: m.get("event") == "initialized", limit)
    pytaj("setBreakpoints", {"source": {"path": os.path.abspath(plik)}, "breakpoints": [{"line": wiersz}]})
    pytaj("configurationDone", {})
    zatrzymanie = r.czekaj(lambda m: m.get("event") == "stopped", limit)
    stos = pytaj("stackTrace", {"threadId": zatrzymanie["body"]["threadId"]})["stackFrames"]
    zakres = pytaj("scopes", {"frameId": stos[0]["id"]})["scopes"][0]["variablesReference"]
    zmienne = pytaj("variables", {"variablesReference": zakres})["variables"]
    wyslij("disconnect", {})
    r.zamknij()
    return stos, zmienne


def main():
    parser = argparse.ArgumentParser(description="Zatrzymanie programu .NET na pułapce i odczyt zmiennych")
    parser.add_argument("apphost")
    parser.add_argument("pulapka", help="PLIK.cs:WIERSZ")
    parser.add_argument("--protokol", choices=["mi", "dap"], default="mi")
    parser.add_argument("--limit", type=int, default=30)
    a = parser.parse_args()
    plik, _, numer = a.pulapka.rpartition(":")
    if not plik or not numer.isdigit() or not os.access(a.apphost, os.X_OK):
        print("BŁĄD: podaj plik wykonywalny apphost i pułapkę w postaci PLIK.cs:WIERSZ", file=sys.stderr)
        return 2
    apphost = os.path.abspath(a.apphost)
    try:
        if a.protokol == "mi":
            ramki, zmienne = przebieg_mi(apphost, plik, int(numer), a.limit)
            for ramka in ramki.replace("},frame={", "}\n{").split("\n"):
                print("ramka:", ramka.split('func="')[1].split('"')[0], "wiersz", ramka.split('line="')[1].split('"')[0])
            for wpis in zmienne.split("{name=")[1:]:
                print("zmienna:", wpis.split('"')[1], "=", wpis.split('value="')[1].split('"')[0])
        else:
            ramki, zmienne = przebieg_dap(apphost, plik, int(numer), a.limit)
            for ramka in ramki:
                print("ramka:", ramka["name"], "wiersz", ramka["line"])
            for zmienna in zmienne:
                print("zmienna:", zmienna["name"], "=", zmienna["value"])
    except TimeoutError:
        print("pułapka nie została osiągnięta w limicie czasu", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `netcoredbg` · danaco-id-0793 · plik `scripts/zatrzymaj-i-pokaz.py`
