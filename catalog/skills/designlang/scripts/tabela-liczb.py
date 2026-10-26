#!/usr/bin/env python3
# skill: designlang
# danaco-id: danaco-id-1075
# program: designlang
# plik: scripts/tabela-liczb.py
"""Tabela porównawcza systemów projektowych kilku stron: jedno wywołanie designlang --json na adres.
Użycie: tabela-liczb.py URL [URL ...]   (wyjście: tabela Markdown na stdout)
Liczby są wiarygodniejsze niż ocena literowa, dlatego tabela pomija kategorie score."""
import json
import os
import subprocess
import sys

KOLUMNY = [
    ("ocena", lambda d: f'{d["score"]["grade"]} {d["score"]["overall"]}/100'),
    ("kolor główny", lambda d: f'{d["colors"]["primary"]["hex"]} (pewność {d["colors"]["primary"]["confidence"]:.0%})'),
    ("kolorów", lambda d: str(len(d["colors"]["all"]))),
    ("rozmiarów pisma", lambda d: str(len(d["typography"]["scale"]))),
    ("wartości odstępów", lambda d: str(len(d["spacing"]["scale"]))),
    ("promieni", lambda d: str(len(d["borders"]["radii"]))),
    ("cieni", lambda d: str(len(d["shadows"]["values"]))),
    ("pary kontrastu błędne", lambda d: f'{d["accessibility"]["failCount"]} z {d["accessibility"]["totalPairs"]}'),
]


def pobierz(url):
    srodowisko = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
    wynik = subprocess.run(
        ["designlang", url, "--json", "-q", "--no-history"],
        capture_output=True, text=True, timeout=240, env=srodowisko,
    )
    if wynik.returncode != 0:
        sys.exit(f"designlang nie odczytał {url}: {wynik.stderr.strip()[-300:]}")
    return json.loads(wynik.stdout)


def main():
    adresy = sys.argv[1:]
    if not adresy:
        sys.exit("użycie: tabela-liczb.py URL [URL ...]")
    dane = [pobierz(u) for u in adresy]
    print("| wskaźnik | " + " | ".join(adresy) + " |")
    print("|---|" + "---|" * len(adresy))
    for nazwa, wyciag in KOLUMNY:
        print(f"| {nazwa} | " + " | ".join(wyciag(d) for d in dane) + " |")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `designlang` · danaco-id-1075 · plik `scripts/tabela-liczb.py`
