# skill: freecadcmd
# danaco-id: danaco-id-0016
# program: freecadcmd
# plik: scripts/siatki_stl.py
"""Dwie siatki STL z jednej bryły: gruba (podgląd WWW) i dokładna (druk 3D).

Zmienne środowiskowe: FCSTD (plik, domyślnie produkt.FCStd) i OBIEKT (domyślnie Wynik).
Wyniki w katalogu bieżącym: podglad.stl (odchylenia 0.5 / 0.5) i druk.stl (0.05 / 0.1);
drukuje liczbę trójkątów każdej siatki.
Uruchomienie: bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/siatki_stl.py
Przed zakończeniem opróżnia stdout, bo freecadcmd gubi wydruki z nieopróżnionego bufora.
"""
import os
import sys

import FreeCAD as App
import Mesh
import MeshPart

PLIK_PODGLADU = "podglad.stl"
PLIK_DRUKU = "druk.stl"

plik = os.environ.get("FCSTD", "produkt.FCStd")
nazwa_obiektu = os.environ.get("OBIEKT", "Wynik")

if not os.path.isfile(plik):
    print(f"brak pliku {plik}")
    sys.stdout.flush()
    sys.exit(1)

doc = App.openDocument(plik)
obiekt = doc.getObject(nazwa_obiektu)
if obiekt is None or not hasattr(obiekt, "Shape"):
    print(f"w dokumencie {plik} nie ma obiektu z bryłą o nazwie {nazwa_obiektu}")
    sys.stdout.flush()
    sys.exit(1)

obiekt_siatki = doc.addObject("Mesh::Feature", "Siatka")


def zapisz_siatke(odchylenie_liniowe, odchylenie_katowe, plik_wyjsciowy):
    siatka = MeshPart.meshFromShape(
        Shape=obiekt.Shape,
        LinearDeflection=odchylenie_liniowe,
        AngularDeflection=odchylenie_katowe,
    )
    obiekt_siatki.Mesh = siatka
    Mesh.export([obiekt_siatki], plik_wyjsciowy)
    return siatka.CountFacets


print(f"gruba: {zapisz_siatke(0.5, 0.5, PLIK_PODGLADU)} trojkatow")
print(f"dokladna: {zapisz_siatke(0.05, 0.1, PLIK_DRUKU)} trojkatow")
sys.stdout.flush()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `freecadcmd` · danaco-id-0016 · plik `scripts/siatki_stl.py`
