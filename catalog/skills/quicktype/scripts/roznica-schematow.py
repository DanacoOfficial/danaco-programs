#!/usr/bin/env python3
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/roznica-schematow.py
"""Porównuje dwa schematy JSON Schema i wypisuje zmiany kontraktu po polsku.

Wiersze: DODANO / USUNIĘTO pole, ZMIANA TYPU, ZMIANA WYMAGALNOŚCI, ZMIANA
WARTOŚCI (wyliczenie). Kod wyjścia: 0 bez różnic, 1 są różnice, 2 błąd użycia.
Zmiana nazwy definicji wygląda jak usunięcie i dodanie całej definicji.
"""
import argparse
import json
import sys


def opis_typu(schemat, definicje):
    if "$ref" in schemat:
        nazwa = schemat["$ref"].rsplit("/", 1)[-1]
        cel = definicje.get(nazwa, {})
        if "properties" in cel or "enum" in cel or not cel:
            return nazwa
        return opis_typu(cel, definicje)
    if "anyOf" in schemat:
        return " | ".join(sorted(opis_typu(x, definicje) for x in schemat["anyOf"]))
    if "enum" in schemat:
        return "enum(" + ",".join(map(str, schemat["enum"])) + ")"
    typ = schemat.get("type", "dowolny")
    if typ == "array":
        return "tablica<" + opis_typu(schemat.get("items", {}), definicje) + ">"
    if typ == "object" and isinstance(schemat.get("additionalProperties"), dict):
        return "mapa<" + opis_typu(schemat["additionalProperties"], definicje) + ">"
    format_pola = schemat.get("format")
    return f"{typ}[{format_pola}]" if format_pola else typ


def splaszcz(schemat):
    wynik = {}
    definicje = schemat.get("definitions", {})
    for nazwa, definicja in definicje.items():
        wymagane = set(definicja.get("required", []))
        for pole, opis in definicja.get("properties", {}).items():
            wynik[f"{nazwa}.{pole}"] = (opis_typu(opis, definicje), pole in wymagane)
        if "enum" in definicja:
            wynik[nazwa] = (opis_typu(definicja, definicje), True)
    return wynik


def wczytaj(sciezka):
    try:
        with open(sciezka, encoding="utf-8") as plik:
            return splaszcz(json.load(plik))
    except (OSError, json.JSONDecodeError) as blad:
        print(f"roznica-schematow: {sciezka}: {blad}", file=sys.stderr)
        sys.exit(2)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("stary")
    parser.add_argument("nowy")
    argumenty = parser.parse_args()
    stary, nowy = wczytaj(argumenty.stary), wczytaj(argumenty.nowy)
    wiersze = []
    for klucz in sorted(set(stary) | set(nowy)):
        if klucz not in stary:
            typ, wymagane = nowy[klucz]
            wiersze.append(f"DODANO {klucz}: {typ} ({'wymagane' if wymagane else 'opcjonalne'})")
        elif klucz not in nowy:
            wiersze.append(f"USUNIĘTO {klucz}: {stary[klucz][0]}")
        else:
            (typ_s, wym_s), (typ_n, wym_n) = stary[klucz], nowy[klucz]
            if typ_s != typ_n:
                etykieta = "ZMIANA WARTOŚCI" if typ_s.startswith("enum(") and typ_n.startswith("enum(") else "ZMIANA TYPU"
                wiersze.append(f"{etykieta} {klucz}: {typ_s} -> {typ_n}")
            if wym_s != wym_n:
                wiersze.append(f"ZMIANA WYMAGALNOŚCI {klucz}: {'wymagane' if wym_s else 'opcjonalne'} -> {'wymagane' if wym_n else 'opcjonalne'}")
    print("\n".join(wiersze) if wiersze else "brak różnic")
    return 1 if wiersze else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/roznica-schematow.py`
