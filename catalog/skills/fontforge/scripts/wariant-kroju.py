# skill: fontforge
# danaco-id: danaco-id-0557
# program: fontforge
# plik: scripts/wariant-kroju.py
"""Tworzy wariant kroju: pochylenie, zmiana szerokości liter i grubości, nowa nazwa rodziny.
Użycie: fontforge -lang=py -script wariant-kroju.py KROJ.otf WYNIK.otf [--pochylenie 10] [--szerokosc 0.9]
[--grubosc 20] [--nazwa "Nazwa Rodziny"]. Kerning nie jest skalowany razem z szerokością liter. Zmiana grubości zostawia część glifów z samoprzecięciami: po niej uruchom kontrola_kroju.py."""
import argparse
import math
import sys

import fontforge
import psMat

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("kroj")
p.add_argument("wynik")
p.add_argument("--pochylenie", type=float, default=0.0, help="kąt pochylenia w stopniach, dodatni w prawo")
p.add_argument("--szerokosc", type=float, default=1.0, help="współczynnik szerokości liter, poniżej 1 zwęża")
p.add_argument("--grubosc", type=int, default=0, help="zmiana grubości kreski w jednostkach em, ujemna chudnie")
p.add_argument("--nazwa", help="nowa nazwa rodziny (ustawia też nazwę pliku PostScript)")
a = p.parse_args(sys.argv[1:])

f = fontforge.open(a.kroj)
f.selection.all()
if a.grubosc:
    for glif in f.glyphs():
        glif.changeWeight(a.grubosc)
if a.szerokosc != 1.0:
    f.transform(psMat.scale(a.szerokosc, 1.0))
if a.pochylenie:
    f.transform(psMat.skew(math.radians(a.pochylenie)))
    f.italicangle = -a.pochylenie
# po przekształceniu kontury mają współrzędne ułamkowe, brak ekstremów i samoprzecięcia po zmianie grubości
for glif in f.glyphs():
    glif.round()
    glif.removeOverlap()
    glif.addExtrema()
    glif.round()
    glif.correctDirection()
if a.nazwa:
    f.familyname = a.nazwa
    f.fontname = a.nazwa.replace(" ", "") + "-Regular"
    f.fullname = a.nazwa
f.generate(a.wynik)
liczba = sum(1 for _ in f.glyphs())
print(f"zapisano {a.wynik}: {liczba} glifów, kąt {f.italicangle}, szerokość x{a.szerokosc}, grubość {a.grubosc:+d}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fontforge` · danaco-id-0557 · plik `scripts/wariant-kroju.py`
