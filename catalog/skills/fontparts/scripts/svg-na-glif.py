# skill: fontparts · danaco-id: danaco-id-0558 · program: fontparts · plik: scripts/svg-na-glif.py
"""Wstawia kształt z pliku SVG jako glif kroju UFO (znak marki, ikona, litera logotypu).

viewBox SVG jest skalowany do zadanej wysokości (domyślnie ascender kroju) i stawiany na linii bazowej;
szerokość glifu = przeskalowana szerokość viewBox. Oś Y SVG jest odwracana, a kierunki konturów
poprawiane (correctDirection), więc otwory zostają otworami. Brak pliku UFO = nowy krój.
Użycie (interpreter fontparts):
    fontparts svg-na-glif.py Kroj.ufo znak.svg --glif znak --kod E000 [--wysokosc 700] [--rodzina "Znak Marki"]
"""
import argparse
import os
import re
import xml.etree.ElementTree as ET

import fontParts.world as fp
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib import SVGPath

parser = argparse.ArgumentParser()
parser.add_argument("ufo")
parser.add_argument("svg")
parser.add_argument("--glif", required=True, help="nazwa glifu, np. znak albo A")
parser.add_argument("--kod", required=True, help="punkt kodowy szesnastkowo, np. E000 (obszar prywatny)")
parser.add_argument("--wysokosc", type=float, help="wysokość viewBox w jednostkach kroju (domyślnie ascender)")
parser.add_argument("--rodzina", default="Znak Marki", help="nazwa rodziny, gdy powstaje nowy krój")
args = parser.parse_args()

if os.path.isdir(args.ufo):
    kroj = fp.OpenFont(args.ufo)
else:
    kroj = fp.NewFont(familyName=args.rodzina, styleName="Regular")
    kroj.info.unitsPerEm, kroj.info.ascender, kroj.info.descender = 1000, 800, -200
    kroj.info.capHeight, kroj.info.xHeight = 700, 500

korzen = ET.parse(args.svg).getroot()
viewbox = korzen.get("viewBox")
if not viewbox:
    raise SystemExit("SVG bez viewBox — dodaj viewBox, żeby znać skalę")
x0, y0, szer, wys = (float(v) for v in re.split(r"[\s,]+", viewbox.strip()))
docelowa = args.wysokosc or kroj.info.ascender
skala = docelowa / wys

if args.glif in kroj:
    kroj.removeGlyph(args.glif)
glif = kroj.newGlyph(args.glif)
glif.unicodes = [int(args.kod, 16)]
glif.width = round(szer * skala)
pioro = TransformPen(glif.getPen(), (skala, 0, 0, -skala, -x0 * skala, (y0 + wys) * skala))
SVGPath(args.svg).draw(pioro)
glif.correctDirection()
kroj.save(args.ufo)
print(f"{args.glif} U+{args.kod.upper()}: konturów {len(glif.contours)}, szerokość {glif.width}, granice {tuple(round(v) for v in glif.bounds)}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fontparts` · danaco-id-0558 · plik `scripts/svg-na-glif.py`
