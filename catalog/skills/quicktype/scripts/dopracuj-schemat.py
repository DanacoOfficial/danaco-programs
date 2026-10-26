#!/usr/bin/env python3
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/dopracuj-schemat.py
"""Nakłada na schemat wnioskowany przez quicktype zatwierdzone poprawki.

Poprawki leżą w osobnym pliku JSON, który wchodzi do repozytorium obok schematu.
Dzięki temu po zmianie próbek schemat surowy powstaje od nowa, a ręczna wiedza
(nazwy, wyliczenia, wzorce) jest nakładana tym samym poleceniem.

Format pliku poprawek:
  {"nazwy": {"Wca": "Podmiot"},
   "ustaw": {"Faktura.status": {"enum": ["nowa", "oplacona"], "type": "string"}},
   "wymagane": {"Podmiot": {"dodaj": ["nazwa"], "usun": ["email"]}}}
Klucz w "ustaw" to Definicja.pole; wartość zastępuje schemat pola w całości.
"""
import argparse
import json
import sys


def zmien_odwolania(wezel, stare, nowe):
    if isinstance(wezel, dict):
        for klucz, wartosc in wezel.items():
            if klucz == "$ref" and wartosc == f"#/definitions/{stare}":
                wezel[klucz] = f"#/definitions/{nowe}"
            else:
                zmien_odwolania(wartosc, stare, nowe)
    elif isinstance(wezel, list):
        for element in wezel:
            zmien_odwolania(element, stare, nowe)


def blad(tekst):
    print(f"dopracuj-schemat: {tekst}", file=sys.stderr)
    sys.exit(2)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("schemat", help="schemat surowy (JSON Schema z quicktype)")
    parser.add_argument("poprawki", help="plik poprawek JSON")
    parser.add_argument("-o", "--wyjscie", required=True, help="schemat dopracowany")
    argumenty = parser.parse_args()
    with open(argumenty.schemat, encoding="utf-8") as plik:
        schemat = json.load(plik)
    with open(argumenty.poprawki, encoding="utf-8") as plik:
        poprawki = json.load(plik)
    definicje = schemat.get("definitions", {})
    for stara, nowa in poprawki.get("nazwy", {}).items():
        if stara not in definicje:
            blad(f"brak definicji {stara} (dostępne: {', '.join(sorted(definicje))})")
        definicje[nowa] = definicje.pop(stara)
        if definicje[nowa].get("title") == stara:
            definicje[nowa]["title"] = nowa
        zmien_odwolania(schemat, stara, nowa)
        if schemat.get("$ref") == f"#/definitions/{stara}":
            schemat["$ref"] = f"#/definitions/{nowa}"
    for sciezka, wartosc in poprawki.get("ustaw", {}).items():
        definicja, _, pole = sciezka.partition(".")
        if definicja not in definicje or pole not in definicje[definicja].get("properties", {}):
            blad(f"brak pola {sciezka}")
        definicje[definicja]["properties"][pole] = wartosc
    for definicja, zmiany in poprawki.get("wymagane", {}).items():
        if definicja not in definicje:
            blad(f"brak definicji {definicja}")
        wymagane = definicje[definicja].setdefault("required", [])
        for pole in zmiany.get("dodaj", []):
            if pole not in definicje[definicja].get("properties", {}):
                blad(f"brak pola {definicja}.{pole}")
            if pole not in wymagane:
                wymagane.append(pole)
        for pole in zmiany.get("usun", []):
            if pole in wymagane:
                wymagane.remove(pole)
        if not wymagane:
            definicje[definicja].pop("required")
    with open(argumenty.wyjscie, "w", encoding="utf-8") as plik:
        json.dump(schemat, plik, ensure_ascii=False, indent=2, sort_keys=False)
        plik.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/dopracuj-schemat.py`
