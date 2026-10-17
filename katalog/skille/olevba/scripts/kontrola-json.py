#!/usr/bin/env python3
# skill: olevba
# danaco-id: danaco-id-0079
# program: olevba
# plik: scripts/kontrola-json.py
import json
import sys

TYPY_RYZYKA = ("AutoExec", "Suspicious", "IOC")


def otworz_wejscie(argumenty):
    if len(argumenty) > 2:
        print("Użycie: kontrola-json.py [WYNIK.json] (bez argumentu czyta standardowe wejście)", file=sys.stderr)
        sys.exit(2)
    if len(argumenty) == 2:
        return open(argumenty[1], encoding="utf-8")
    return sys.stdin


def wczytaj_wynik(strumien):
    try:
        return json.load(strumien)
    except json.JSONDecodeError as blad:
        print(f"Wejście nie jest poprawnym JSON z olevba -j: {blad}", file=sys.stderr)
        sys.exit(2)


def znajdz_wskazania(wynik):
    obiekty = wynik if isinstance(wynik, list) else [wynik]
    wskazania = []
    for obiekt in obiekty:
        if not isinstance(obiekt, dict):
            continue
        for analiza in obiekt.get("analysis") or []:
            if analiza.get("type") in TYPY_RYZYKA:
                wskazania.append(analiza)
    return wskazania


def main():
    with otworz_wejscie(sys.argv) as strumien:
        wskazania = znajdz_wskazania(wczytaj_wynik(strumien))
    for wskazanie in wskazania:
        opis = wskazanie.get("description", "")
        print(f"{wskazanie['type']}\t{wskazanie.get('keyword', '')}\t{opis}")
    sys.exit(1 if wskazania else 0)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `olevba` · danaco-id-0079 · plik `scripts/kontrola-json.py`
