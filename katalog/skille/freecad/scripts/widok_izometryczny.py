# skill: freecad
# danaco-id: danaco-id-0015
# program: freecad
# plik: scripts/widok_izometryczny.py
import os
import sys

import FreeCAD as App
import FreeCADGui as Gui
import Part

plik = os.environ.get("PLIK")
wynik = os.path.abspath(os.environ.get("WYNIK", "widok.png"))
szerokosc = int(os.environ.get("SZEROKOSC", "800"))
wysokosc = int(os.environ.get("WYSOKOSC", "600"))
tlo = os.environ.get("TLO", "White")

if plik and plik.lower().endswith(".fcstd"):
    doc = App.openDocument(os.path.abspath(plik))
elif plik:
    doc = App.newDocument("Widok")
    if plik.lower().endswith(".stl"):
        import Mesh
        Mesh.insert(os.path.abspath(plik), doc.Name)
    else:
        Part.insert(os.path.abspath(plik), doc.Name)
else:
    doc = App.newDocument("Widok")
    korpus = doc.addObject("Part::Feature", "Korpus")
    otwor = Part.makeCylinder(10, 30, App.Vector(50, 30, 0))
    korpus.Shape = Part.makeBox(100, 60, 30).cut(otwor)
doc.recompute()

# Bez odświeżenia przed i po zmianie kamery zapis łapie widok z góry.
Gui.updateGui()
widok = Gui.activeDocument().activeView()
widok.viewIsometric()
widok.fitAll()
Gui.updateGui()
widok.saveImage(wynik, szerokosc, wysokosc, tlo)
print(f"zapisano {os.path.basename(wynik)} {szerokosc}x{wysokosc}, obiektow: {len(doc.Objects)}")
sys.stdout.flush()

App.closeDocument(doc.Name)
Gui.getMainWindow().close()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `freecad` · danaco-id-0015 · plik `scripts/widok_izometryczny.py`
