#!/usr/bin/env python3
# skill: radon
# danaco-id: danaco-id-0844
# program: radon
# plik: scripts/radon-prog.py
"""Kontrola złożoności: czyta wynik `radon cc -j` i zgłasza bloki powyżej progu.

Użycie: radon-prog.py WYNIK.json PROG
Kod wyjścia: 0 brak przekroczeń, 1 są bloki powyżej progu, 2 plik z błędem analizy albo złe wywołanie.
"""
import json
import sys


def main():
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    with open(sys.argv[1], encoding="utf-8") as plik:
        wynik = json.load(plik)
    prog = int(sys.argv[2])
    przekroczenia = 0
    bledy = 0
    for sciezka, bloki in sorted(wynik.items()):
        if isinstance(bloki, dict) and "error" in bloki:
            print(f"{sciezka}: błąd analizy: {bloki['error']}", file=sys.stderr)
            bledy += 1
            continue
        for blok in bloki:
            if blok["complexity"] > prog:
                przekroczenia += 1
                print(f"{sciezka}:{blok['lineno']} {blok['name']} {blok['complexity']} {blok['rank']}")
    if bledy:
        return 2
    return 1 if przekroczenia else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `radon` · danaco-id-0844 · plik `scripts/radon-prog.py`
