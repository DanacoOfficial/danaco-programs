# skill: python-kolor · danaco-id: danaco-id-0601 · program: python-kolor · plik: scripts/zamien-kolor-svg.py
"""Zamienia jeden kolor na inny w pliku SVG: atrybuty fill, stroke, stop-color i te same
właściwości w atrybucie style. Kolory porównuje po wartości (#ff0000, #F00, red, rgb(255,0,0)
to ten sam kolor). Odwołania url(#gradient) pomija — gradient zmienia się przez jego <stop>.
Uruchamiaj interpreterem python-kolor (inkex):
    python-kolor zamien-kolor-svg.py we.svg wy.svg '#ff0000' '#7c5cff'
"""
import sys

import inkex

WLASCIWOSCI = ("fill", "stroke", "stop-color")


def ten_sam(wartosc, wzor):
    if not wartosc or wartosc.startswith("url(") or wartosc in ("none", "currentColor"):
        return False
    try:
        return inkex.Color(wartosc) == wzor
    except inkex.colors.ColorError:
        return False


if len(sys.argv) != 5:
    raise SystemExit("użycie: zamien-kolor-svg.py we.svg wy.svg STARY NOWY")
wejscie, wyjscie, stary, nowy = sys.argv[1:]
wzor = inkex.Color(stary)
dokument = inkex.load_svg(wejscie)
zmian = 0
for element in dokument.getroot().iter():
    if not isinstance(element, inkex.BaseElement):
        continue
    for nazwa in WLASCIWOSCI:
        if ten_sam(element.get(nazwa), wzor):
            element.set(nazwa, nowy)
            zmian += 1
        styl = element.style
        if ten_sam(styl.get(nazwa), wzor):
            styl[nazwa] = nowy
            zmian += 1
dokument.write(wyjscie)
print(f"zmienionych wartości: {zmian}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-kolor` · danaco-id-0601 · plik `scripts/zamien-kolor-svg.py`
