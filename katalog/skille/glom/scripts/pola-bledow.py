#!/usr/bin/env python3
# skill: glom
# danaco-id: danaco-id-0137
# program: glom
# plik: scripts/pola-bledow.py
# Sprawdza każde pole specyfikacji osobno i podaje wszystkie zawodzące (glom zatrzymuje się na pierwszym); SPEC.py to kod zaufany.
# Użycie: SRODOWISKO_PYTHON pola-bledow.py SPEC.py DANE.json (SPEC.py zawiera słownik specyfikacji).
import json
import sys

import glom as biblioteka

if len(sys.argv) != 3:
    sys.exit("użycie: pola-bledow.py SPEC.py DANE.json")

spec = eval(open(sys.argv[1], encoding="utf-8").read(), dict(vars(biblioteka)))
dane = json.load(open(sys.argv[2], encoding="utf-8"))
if not isinstance(spec, dict):
    sys.exit("specyfikacja musi być słownikiem pól")

bledy = 0
for pole, podspec in spec.items():
    try:
        wynik = biblioteka.glom(dane, podspec)
        print(f"OK     {pole} = {json.dumps(wynik, ensure_ascii=False)}")
    except biblioteka.GlomError as blad:
        bledy += 1
        print(f"BŁĄD   {pole}: {str(blad).strip().splitlines()[-1]}")
sys.exit(1 if bledy else 0)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `glom` · danaco-id-0137 · plik `scripts/pola-bledow.py`
