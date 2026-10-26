# skill: freecadcmd
# danaco-id: danaco-id-0016
# program: freecadcmd
# plik: scripts/dwie_kostki.py
"""Przykład modelu do poprawy: dwie stykające się kostki jako Compound.

Zmienna środowiskowa BOK (domyślnie 10, milimetry). Zapisuje dwie.step i dwie.stl;
kontrola_bryly.py zgłasza w pliku STEP dwie bryły, a w siatce brak szczelności.
Naprawa: a.fuse(b).removeSplitter() daje jedną bryłę.
Uruchomienie: bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/dwie_kostki.py
Przed zakończeniem opróżnia stdout, bo freecadcmd gubi wydruki z nieopróżnionego bufora.
"""
import os
import sys

import FreeCAD as App
import Part

try:
    bok = float(os.environ.get("BOK", "10"))
except ValueError:
    print("zmienna BOK musi być liczbą")
    sys.stdout.flush()
    sys.exit(1)

if bok <= 0:
    print("zmienna BOK musi być dodatnia")
    sys.stdout.flush()
    sys.exit(1)

doc = App.newDocument("Dwie")
pierwsza = Part.makeBox(bok, bok, bok)
druga = Part.makeBox(bok, bok, bok, App.Vector(bok, 0, 0))

obiekt = doc.addObject("Part::Feature", "Dwie")
obiekt.Shape = Part.makeCompound([pierwsza, druga])
doc.recompute()

Part.export([obiekt], "dwie.step")
Part.export([obiekt], "dwie.stl")
print(f"zapisano dwie.step i dwie.stl, kostki o boku {bok:g} mm")
sys.stdout.flush()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `freecadcmd` · danaco-id-0016 · plik `scripts/dwie_kostki.py`
