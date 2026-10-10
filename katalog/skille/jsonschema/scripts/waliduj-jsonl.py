#!/usr/bin/env python3
# skill: jsonschema
# danaco-id: danaco-id-0758
# program: jsonschema
# plik: scripts/waliduj-jsonl.py
"""Waliduje plik JSON Lines (albo pojedynczy plik JSON) względem schematu biblioteką jsonschema.

Użycie: python-notatniki waliduj-jsonl.py SCHEMAT.json DANE.jsonl [--bez-formatow]
Odwołania $ref rozwiązuje lokalnie: każdy plik *.json z katalogu schematu jest rejestrowany
pod swoim $id albo pod nazwą pliku, więc walidacja nie sięga do sieci. Kod wyjścia 1 przy błędach.
"""
import json
import sys
from pathlib import Path

from jsonschema.validators import validator_for
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012


def rejestr(katalog):
    zasoby = []
    for plik in sorted(katalog.glob("*.json")):
        tresc = json.loads(plik.read_text(encoding="utf-8"))
        if not isinstance(tresc, dict):
            continue
        zasob = Resource.from_contents(tresc, default_specification=DRAFT202012)
        zasoby.append((tresc.get("$id", plik.name), zasob))
    return Registry().with_resources(zasoby)


def dokumenty(sciezka):
    tekst = sciezka.read_text(encoding="utf-8")
    if sciezka.suffix != ".jsonl":
        yield 1, tekst
        return
    for nr, linia in enumerate(tekst.splitlines(), 1):
        if linia.strip():
            yield nr, linia


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(argumenty) != 2:
        sys.exit(__doc__)
    schemat_plik, dane = Path(argumenty[0]), Path(argumenty[1])
    schemat = json.loads(schemat_plik.read_text(encoding="utf-8"))
    walidator_klasa = validator_for(schemat)
    walidator_klasa.check_schema(schemat)
    opcje = {"registry": rejestr(schemat_plik.parent)}
    if "--bez-formatow" not in sys.argv:
        opcje["format_checker"] = walidator_klasa.FORMAT_CHECKER
    walidator = walidator_klasa(schemat, **opcje)
    bledy = 0
    for nr, tekst in dokumenty(dane):
        try:
            dokument = json.loads(tekst)
        except json.JSONDecodeError as blad:
            print(f"{dane}:{nr}: niepoprawny JSON: {blad.msg} (kolumna {blad.colno})")
            bledy += 1
            continue
        for blad in walidator.iter_errors(dokument):
            print(f"{dane}:{nr}: {blad.json_path}: {blad.message}")
            bledy += 1
    print(f"błędów: {bledy}", file=sys.stderr)
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jsonschema` · danaco-id-0758 · plik `scripts/waliduj-jsonl.py`
