#!/usr/bin/env python3
# skill: dpkg
# danaco-id: danaco-id-1216
# program: dpkg
# plik: scripts/ocen-weryfikacje.py
# Klasyfikuje wynik dpkg -V (format rpm): zmienione pliki konfiguracyjne, zmienione pliki programów, braki
# i wiersze niesprawdzone z braku uprawnień. Kody wyjścia: 0 czysto, 1 uwagi, 2 zmienione pliki programów.
import argparse
import re
import subprocess
import sys

WIERSZ = re.compile(r"^(missing  |[?.A-Za-z0-9]{9}) ([c ]) (/.*?)(?: \((.+)\))?$")
BRAK_UPRAWNIEN = ("Brak dostępu", "Permission denied")
KATEGORIE = {
    "program-zmieniony": "ALARM: zmieniony plik programu (nie konfiguracja)",
    "program-brak": "UWAGA: brak pliku pakietu",
    "konfiguracja-zmieniona": "informacja: zmieniony plik konfiguracyjny",
    "konfiguracja-brak": "informacja: usunięty plik konfiguracyjny",
    "niesprawdzony": "nie sprawdzono: brak uprawnień do odczytu (powtórz z roota)",
}


def klasyfikuj(flagi, konfiguracja, komunikat):
    if flagi.startswith("missing"):
        if komunikat and any(t in komunikat for t in BRAK_UPRAWNIEN):
            return "niesprawdzony"
        return "konfiguracja-brak" if konfiguracja else "program-brak"
    if flagi == "?" * 9:
        return "niesprawdzony"
    if konfiguracja:
        return "konfiguracja-zmieniona"
    return "program-zmieniony"


def pakiet_pliku(sciezka):
    wynik = subprocess.run(["dpkg", "-S", sciezka], capture_output=True, text=True,
                           env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"})
    return wynik.stdout.split(":", 1)[0] if wynik.returncode == 0 else "nieznany pakiet"


def main():
    parser = argparse.ArgumentParser(description="Klasyfikacja wyniku dpkg -V")
    parser.add_argument("plik", nargs="?", help="plik z wynikiem dpkg -V; bez pliku czyta wejście")
    parser.add_argument("--pakiety", action="store_true", help="dla plików ALARM i UWAGA ustal pakiet (dpkg -S)")
    args = parser.parse_args()
    tekst = open(args.plik, encoding="utf-8").read() if args.plik else sys.stdin.read()
    grupy = {k: [] for k in KATEGORIE}
    nierozpoznane = []
    for wiersz in tekst.splitlines():
        if not wiersz.strip():
            continue
        m = WIERSZ.match(wiersz)
        if not m:
            nierozpoznane.append(wiersz)
            continue
        flagi, znacznik, sciezka, komunikat = m.groups()
        grupy[klasyfikuj(flagi, znacznik == "c", komunikat)].append((flagi.strip(), sciezka))
    for klucz, opis in KATEGORIE.items():
        if not grupy[klucz]:
            continue
        print(f"{opis}: {len(grupy[klucz])}")
        for flagi, sciezka in grupy[klucz]:
            dopisek = f" [{pakiet_pliku(sciezka)}]" if args.pakiety and klucz.startswith("program") else ""
            print(f"  {flagi:9} {sciezka}{dopisek}")
    for wiersz in nierozpoznane:
        print(f"nierozpoznany wiersz: {wiersz}", file=sys.stderr)
    kod = 2 if grupy["program-zmieniony"] else 1 if grupy["program-brak"] or grupy["niesprawdzony"] else 0
    print(f"podsumowanie: {('czysto', 'do sprawdzenia', 'zmienione pliki programów')[kod]}")
    return kod


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dpkg` · danaco-id-1216 · plik `scripts/ocen-weryfikacje.py`
