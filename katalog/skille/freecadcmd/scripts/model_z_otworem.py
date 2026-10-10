# skill: freecadcmd
# danaco-id: danaco-id-0016
# program: freecadcmd
# plik: scripts/model_z_otworem.py
"""Prostopadłościan z otworem przelotowym (operacja Cut).

Zapisuje PREFIKS.FCStd, PREFIKS.step i PREFIKS.stl w katalogu bieżącym i drukuje objętość.
Zmienne środowiskowe (wartości domyślne): PREFIKS (produkt), DLUGOSC (100), SZEROKOSC (60),
WYSOKOSC (30), PROMIEN_OTWORU (10); wymiary w milimetrach.
Uruchomienie: bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/model_z_otworem.py
Przed zakończeniem opróżnia stdout, bo freecadcmd gubi wydruki z nieopróżnionego bufora.
"""
import os
import sys

import FreeCAD as App
import Part


def wymiar(nazwa, domyslna):
    tekst = os.environ.get(nazwa, domyslna)
    try:
        wartosc = float(tekst)
    except ValueError:
        print(f"zmienna {nazwa} musi być liczbą, otrzymano: {tekst}")
        sys.stdout.flush()
        sys.exit(1)
    if wartosc <= 0:
        print(f"zmienna {nazwa} musi być dodatnia, otrzymano: {tekst}")
        sys.stdout.flush()
        sys.exit(1)
    return wartosc


prefiks = os.environ.get("PREFIKS", "produkt")
dlugosc = wymiar("DLUGOSC", "100")
szerokosc = wymiar("SZEROKOSC", "60")
wysokosc = wymiar("WYSOKOSC", "30")
promien = wymiar("PROMIEN_OTWORU", "10")

doc = App.newDocument("Produkt")
korpus = doc.addObject("Part::Box", "Korpus")
korpus.Length, korpus.Width, korpus.Height = dlugosc, szerokosc, wysokosc

otwor = doc.addObject("Part::Cylinder", "Otwor")
otwor.Radius = promien
otwor.Height = wysokosc + 10
otwor.Placement.Base = App.Vector(dlugosc / 2, szerokosc / 2, -5)

wynik = doc.addObject("Part::Cut", "Wynik")
wynik.Base, wynik.Tool = korpus, otwor
doc.recompute()

doc.saveAs(f"{prefiks}.FCStd")
Part.export([wynik], f"{prefiks}.step")
Part.export([wynik], f"{prefiks}.stl")

print(f"objetosc {wynik.Shape.Volume:.2f} mm3")
sys.stdout.flush()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `freecadcmd` · danaco-id-0016 · plik `scripts/model_z_otworem.py`
