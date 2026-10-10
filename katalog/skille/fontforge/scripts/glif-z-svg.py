# skill: fontforge
# danaco-id: danaco-id-0557
# program: fontforge
# plik: scripts/glif-z-svg.py
"""Wstawia kontur z pliku SVG jako nowy glif kroju (znak marki, ikona, ligatura własna).
Użycie: fontforge -lang=py -script glif-z-svg.py KROJ.otf WYNIK.otf ZNAK.svg [--kod E000] [--nazwa znak_marki]
[--wysokosc 700] [--odstep 40]. Glif trafia w obszar prywatny Unicode, a jego wysokość wynika z --wysokosc (jednostki em)."""
import argparse
import sys

import fontforge
import psMat

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("kroj")
p.add_argument("wynik")
p.add_argument("svg")
p.add_argument("--kod", default="E000", help="punkt kodowy szesnastkowo, domyślnie E000")
p.add_argument("--nazwa", default="znak_marki")
p.add_argument("--wysokosc", type=int, default=700, help="wysokość znaku w jednostkach em")
p.add_argument("--odstep", type=int, default=40, help="odstęp po bokach w jednostkach em")
a = p.parse_args(sys.argv[1:])

f = fontforge.open(a.kroj)
g = f.createChar(int(a.kod, 16), a.nazwa)
g.clear()
g.importOutlines(a.svg)
xmin, ymin, xmax, ymax = g.boundingBox()
if ymax - ymin <= 0:
    sys.exit("plik SVG nie zawiera konturu")
skala = a.wysokosc / (ymax - ymin)
g.transform(psMat.scale(skala))
xmin, ymin, xmax, ymax = g.boundingBox()
g.transform(psMat.translate(a.odstep - xmin, -ymin))
g.removeOverlap()
g.correctDirection()
g.round()
xmin, ymin, xmax, ymax = g.boundingBox()
g.width = int(xmax + a.odstep)
f.generate(a.wynik)
print(f"zapisano {a.wynik}: glif {a.nazwa} U+{int(a.kod, 16):04X}, szerokość {g.width}, wysokość {int(ymax - ymin)}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fontforge` · danaco-id-0557 · plik `scripts/glif-z-svg.py`
