# skill: freecadcmd
# danaco-id: danaco-id-0016
# program: freecadcmd
# plik: scripts/pomiary.py
"""Pomiary obiektu z dokumentu FCStd: objętość, pole powierzchni, wymiary prostopadłościanu
otaczającego, środek masy i poprawność geometryczna.

Zmienne środowiskowe: FCSTD (plik, domyślnie produkt.FCStd) i OBIEKT (nazwa obiektu,
domyślnie Wynik). Uruchomienie: bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/pomiary.py
Przed zakończeniem opróżnia stdout, bo freecadcmd gubi wydruki z nieopróżnionego bufora.
"""
import os
import sys

import FreeCAD as App

plik = os.environ.get("FCSTD", "produkt.FCStd")
nazwa_obiektu = os.environ.get("OBIEKT", "Wynik")


def zakoncz_bledem(komunikat):
    print(komunikat)
    sys.stdout.flush()
    sys.exit(1)


if not os.path.isfile(plik):
    zakoncz_bledem(f"brak pliku {plik}")

doc = App.openDocument(plik)
obiekt = doc.getObject(nazwa_obiektu)
if obiekt is None or not hasattr(obiekt, "Shape"):
    zakoncz_bledem(f"w dokumencie {plik} nie ma obiektu z bryłą o nazwie {nazwa_obiektu}")

ksztalt = obiekt.Shape
bbox = ksztalt.BoundBox
if hasattr(ksztalt, "CenterOfMass"):
    srodek = ksztalt.CenterOfMass
elif ksztalt.Solids:
    objetosc_bryl = sum(b.Volume for b in ksztalt.Solids)
    srodek = sum((b.CenterOfMass * b.Volume for b in ksztalt.Solids), App.Vector()) * (1 / objetosc_bryl)
else:
    zakoncz_bledem(f"obiekt {nazwa_obiektu} nie ma brył, nie da się policzyć środka masy")

print(f"objetosc {ksztalt.Volume:.2f} mm3")
print(f"pole {ksztalt.Area:.2f} mm2")
print(f"bbox {bbox.XLength:.2f} x {bbox.YLength:.2f} x {bbox.ZLength:.2f} mm")
print(f"srodek masy {srodek.x:.2f} {srodek.y:.2f} {srodek.z:.2f}")
print(f"poprawna {ksztalt.isValid()}")
sys.stdout.flush()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `freecadcmd` · danaco-id-0016 · plik `scripts/pomiary.py`
