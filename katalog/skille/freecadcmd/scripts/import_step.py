# skill: freecadcmd
# danaco-id: danaco-id-0016
# program: freecadcmd
# plik: scripts/import_step.py
"""Import pliku STEP i pomiar każdego obiektu z bryłą: objętość i wymiary prostopadłościanu
otaczającego.

Zmienna środowiskowa: PLIK_STEP (domyślnie produkt.step w katalogu bieżącym).
Uruchomienie: bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/import_step.py
Przed zakończeniem opróżnia stdout, bo freecadcmd gubi wydruki z nieopróżnionego bufora.
"""
import os
import sys

import FreeCAD as App
import Import

plik = os.environ.get("PLIK_STEP", "produkt.step")

if not os.path.isfile(plik):
    print(f"brak pliku {plik}")
    sys.stdout.flush()
    sys.exit(1)

doc = App.newDocument("Import")
Import.insert(plik, doc.Name)

zmierzone = 0
for obiekt in doc.Objects:
    if not hasattr(obiekt, "Shape") or obiekt.Shape.isNull():
        continue
    bbox = obiekt.Shape.BoundBox
    print(f"{obiekt.Name}: objetosc {obiekt.Shape.Volume:.2f} mm3")
    print(f"{obiekt.Name}: bbox {bbox.XLength:.2f} x {bbox.YLength:.2f} x {bbox.ZLength:.2f} mm")
    zmierzone += 1

if zmierzone == 0:
    print(f"plik {plik} nie zawiera obiektów z bryłą")
    sys.stdout.flush()
    sys.exit(1)

sys.stdout.flush()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `freecadcmd` · danaco-id-0016 · plik `scripts/import_step.py`
