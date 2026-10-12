#!/usr/bin/env python3
# skill: glom
# danaco-id: danaco-id-0137
# program: glom
# plik: scripts/ndjson-glom.py
"""Stosuje specyfikację glom do każdego wiersza pliku JSON Lines i zapisuje wyniki jako JSON Lines.

Użycie: ndjson-glom.py SPEC [PLIK.jsonl] [--pelna] [--pomijaj-bledy]
SPEC to literał Pythona (napis, krotka, lista, słownik); z --pelna to wyrażenie z Coalesce, SKIP, T, sum, len
i lambdami, które wykonuje kod, więc nie może pochodzić z danych od klienta. Bez PLIK czyta stdin.
Specyfikacja nieliteralna bez --pelna kończy się kodem 2. Błędny wiersz kończy przetwarzanie kodem 1 z numerem wiersza; z --pomijaj-bledy jest pomijany, błędy trafiają na
stderr, a kod wyjścia to 1, jeśli którykolwiek wystąpił. Wynik ma znaki spoza ASCII zapisane wprost.
Interpreter z biblioteką glom: /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python
"""
import argparse
import ast
import json
import sys

from glom import SKIP, Coalesce, GlomError, T, glom


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("spec")
    parser.add_argument("plik", nargs="?")
    parser.add_argument("--pelna", action="store_true")
    parser.add_argument("--pomijaj-bledy", action="store_true")
    argumenty = parser.parse_args()
    if argumenty.pelna:
        spec = eval(argumenty.spec, {"Coalesce": Coalesce, "SKIP": SKIP, "T": T, "sum": sum, "len": len})
    else:
        try:
            spec = ast.literal_eval(argumenty.spec)
        except (ValueError, SyntaxError):
            print("BŁĄD: specyfikacja nie jest literałem (sum, Coalesce, lambda wymagają --pelna)", file=sys.stderr)
            return 2
    zrodlo = open(argumenty.plik, encoding="utf-8") if argumenty.plik else sys.stdin
    bledy = 0
    for numer, wiersz in enumerate(zrodlo, 1):
        if not wiersz.strip():
            continue
        try:
            print(json.dumps(glom(json.loads(wiersz), spec), ensure_ascii=False))
        except (GlomError, ValueError) as blad:
            bledy += 1
            print(f"wiersz {numer}: {str(blad).strip().splitlines()[-1]}", file=sys.stderr)
            if not argumenty.pomijaj_bledy:
                return 1
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `glom` · danaco-id-0137 · plik `scripts/ndjson-glom.py`
