#!/usr/bin/env python3
# skill: git-sizer
# danaco-id: danaco-id-0716
# program: git-sizer
# plik: scripts/alarmy.py
"""Wypisuje metryki z `git-sizer --json --json-version=2`, których levelOfConcern przekracza próg.

Użycie: git-sizer --json --json-version=2 | python3 alarmy.py [PROG]
PROG domyślnie 1.0 (wartość równa progowi, przy którym narzędzie zaczyna ostrzegać).
Kod wyjścia: 0 brak alarmów, 1 są alarmy, 2 błędne wejście.
"""
import json
import sys


def main() -> int:
    prog = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    try:
        dane = json.load(sys.stdin)
    except ValueError as blad:
        print(f"błędny JSON: {blad}", file=sys.stderr)
        return 2
    alarmy = sorted(
        ((klucz, wartosc) for klucz, wartosc in dane.items()
         if isinstance(wartosc, dict) and wartosc.get("levelOfConcern", 0) >= prog),
        key=lambda para: -para[1]["levelOfConcern"],
    )
    for klucz, wartosc in alarmy:
        print(f"{klucz}: {wartosc['value']} {wartosc.get('unit', '')} "
              f"(próg {wartosc['referenceValue']}, poziom {wartosc['levelOfConcern']:.2f})")
    if not alarmy:
        print("brak alarmów")
    return 1 if alarmy else 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `git-sizer` · danaco-id-0716 · plik `scripts/alarmy.py`
