# skill: freecadcmd
# danaco-id: danaco-id-0016
# program: freecadcmd
# plik: scripts/wyciagniecie_walca.py
"""PartDesign: Body, szkic okręgu na płaszczyźnie XY i Pad.

Zmienne środowiskowe (wartości domyślne): PROMIEN (15) i DLUGOSC (50), w milimetrach.
Zapisuje uchwyt.step w katalogu bieżącym i drukuje poprawność oraz objętość.
Uruchomienie: bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/wyciagniecie_walca.py
Przed zakończeniem opróżnia stdout, bo freecadcmd gubi wydruki z nieopróżnionego bufora.
"""
import os
import sys

import FreeCAD as App
import Part

try:
    promien = float(os.environ.get("PROMIEN", "15"))
    dlugosc = float(os.environ.get("DLUGOSC", "50"))
except ValueError:
    print("zmienne PROMIEN i DLUGOSC muszą być liczbami")
    sys.stdout.flush()
    sys.exit(1)

if promien <= 0 or dlugosc <= 0:
    print("zmienne PROMIEN i DLUGOSC muszą być dodatnie")
    sys.stdout.flush()
    sys.exit(1)

doc = App.newDocument("Uchwyt")
bryla = doc.addObject("PartDesign::Body", "Bryla")
szkic = bryla.newObject("Sketcher::SketchObject", "Szkic")
szkic.AttachmentSupport = (doc.getObject("XY_Plane"), [""])
szkic.MapMode = "FlatFace"
szkic.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), promien), False)

wyciagniecie = bryla.newObject("PartDesign::Pad", "Wyciagniecie")
wyciagniecie.Profile = szkic
wyciagniecie.Length = dlugosc
doc.recompute()

Part.export([wyciagniecie], "uchwyt.step")
print(f"poprawne {wyciagniecie.isValid()}")
print(f"objetosc {wyciagniecie.Shape.Volume:.2f} mm3")
sys.stdout.flush()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `freecadcmd` · danaco-id-0016 · plik `scripts/wyciagniecie_walca.py`
