#!/usr/bin/env python3
# skill: frictionless
# danaco-id: danaco-id-0135
# program: frictionless
# plik: scripts/bledy.py
"""Lista błędów z raportu `frictionless validate … --json` w postaci czytelnej dla klienta.

Użycie: bledy.py RAPORT.json
Każdy błąd w osobnym wierszu: typ, numer wiersza (nagłówek = 1), nazwa pola, rozdzielone tabulatorem.
Kod wyjścia 1, gdy raport wskazuje dane niepoprawne, 2 przy nieczytelnym raporcie.
"""
import json
import sys


def wiersze_bledow(raport):
    for zadanie in raport.get("tasks", []):
        for blad in zadanie.get("errors", []):
            czesci = [blad["type"]]
            if blad.get("rowNumber") is not None:
                czesci.append(f"wiersz {blad['rowNumber']}")
            if blad.get("fieldName"):
                czesci.append(f"pole {blad['fieldName']}")
            yield "\t".join(czesci)


def main():
    if len(sys.argv) != 2:
        sys.exit("użycie: bledy.py RAPORT.json")
    try:
        with open(sys.argv[1], encoding="utf-8") as plik:
            raport = json.load(plik)
    except (OSError, json.JSONDecodeError) as blad:
        print(f"nieczytelny raport: {blad}", file=sys.stderr)
        sys.exit(2)
    for wiersz in wiersze_bledow(raport):
        print(wiersz)
    print("poprawny:", raport.get("valid"))
    sys.exit(0 if raport.get("valid") else 1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `frictionless` · danaco-id-0135 · plik `scripts/bledy.py`
