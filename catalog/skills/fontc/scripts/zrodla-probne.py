# skill: fontc · danaco-id: danaco-id-0556 · program: fontc · plik: scripts/zrodla-probne.py
"""Tworzy małe źródła kroju do prób kompilacji: dwa wzorce UFO (Light 300 i Bold 700) z glifami
space, nbspace, I, A, V, kerningiem A–V i wspólnym features.fea oraz plik Proba.designspace z osią wght.
Opcja --rozne-fea zapisuje we wzorcu Bold inną treść features.fea (do pokazania błędu fontc).
Uruchamiaj interpreterem fontparts:  fontparts zrodla-probne.py KATALOG [--rozne-fea]
"""
import argparse
import os

import fontParts.world as fp

parser = argparse.ArgumentParser()
parser.add_argument("katalog")
parser.add_argument("--rozne-fea", action="store_true")
args = parser.parse_args()
os.makedirs(args.katalog, exist_ok=True)

for styl, waga, grubosc in (("Light", 300, 60), ("Bold", 700, 180)):
    f = fp.NewFont(familyName="Proba", styleName=styl)
    f.info.unitsPerEm, f.info.ascender, f.info.descender = 1000, 750, -250
    f.info.capHeight, f.info.xHeight, f.info.openTypeOS2WeightClass = 700, 500, waga
    for nazwa, kod, szer in (("space", 0x20, 250), ("nbspace", 0xA0, 250)):
        g = f.newGlyph(nazwa); g.unicodes = [kod]; g.width = szer
    g = f.newGlyph("I"); g.unicodes = [0x49]; g.width = 200 + grubosc
    p = g.getPen(); p.moveTo((100, 0)); p.lineTo((100, 700)); p.lineTo((100 + grubosc, 700)); p.lineTo((100 + grubosc, 0)); p.closePath()
    for nazwa, kod in (("A", 0x41), ("V", 0x56)):
        g = f.newGlyph(nazwa); g.unicodes = [kod]; g.width = 600
        p = g.getPen()
        if nazwa == "A":
            p.moveTo((50, 0)); p.lineTo((300, 700)); p.lineTo((550, 0)); p.lineTo((550 - grubosc, 0)); p.lineTo((300, 500)); p.lineTo((50 + grubosc, 0)); p.closePath()
        else:
            p.moveTo((50, 700)); p.lineTo((300, 0)); p.lineTo((550, 700)); p.lineTo((550 - grubosc, 700)); p.lineTo((300, 200)); p.lineTo((50 + grubosc, 700)); p.closePath()
    f.kerning[("A", "V")] = -60
    f.features.text = "languagesystem DFLT dflt;\n" + ("feature ss01 { sub A by V; } ss01;\n" if args.rozne_fea and styl == "Bold" else "")
    f.save(os.path.join(args.katalog, f"Proba-{styl}.ufo"))

with open(os.path.join(args.katalog, "Proba.designspace"), "w", encoding="utf-8") as plik:
    plik.write("""<?xml version='1.0' encoding='UTF-8'?>
<designspace format="5.0">
  <axes><axis tag="wght" name="Weight" minimum="300" default="300" maximum="700"/></axes>
  <sources>
    <source filename="Proba-Light.ufo" name="Light"><location><dimension name="Weight" xvalue="300"/></location></source>
    <source filename="Proba-Bold.ufo" name="Bold"><location><dimension name="Weight" xvalue="700"/></location></source>
  </sources>
</designspace>
""")
print("źródła:", ", ".join(sorted(os.listdir(args.katalog))))
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fontc` · danaco-id-0556 · plik `scripts/zrodla-probne.py`
