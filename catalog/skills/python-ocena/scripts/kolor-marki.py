#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/kolor-marki.py
"""Odległość koloru w obrazie od koloru marki w ΔE2000: dla obszaru albo dla najbliższych pikseli całego obrazu.

Użycie: python-ocena kolor-marki.py OBRAZ "#rrggbb" [--obszar x,y,szer,wys]
Z --obszar: mediana koloru obszaru. Bez: mediana 2% pikseli najbliższych kolorowi marki (znajduje pole marki w obrazie).
Wynik TSV: plik, kolor_obrazu, dE, werdykt. Progi: dE ≤ 2 zgodny, 2–5 do sprawdzenia, > 5 inny kolor (references/kolor-i-daltonizm.md).
Kod wyjścia: 0 zgodny, 1 pozostałe, 2 błąd użycia.
"""
import sys

import colour
import numpy as np
from PIL import Image


def lab(rgb):
    return colour.XYZ_to_Lab(colour.sRGB_to_XYZ(np.asarray(rgb, dtype=float) / 255.0))


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    obszar = None
    if "--obszar" in sys.argv:
        wartosc = sys.argv[sys.argv.index("--obszar") + 1]
        argumenty.remove(wartosc)
        obszar = [int(x) for x in wartosc.split(",")]
    if len(argumenty) != 2:
        sys.exit('Użycie: python-ocena kolor-marki.py OBRAZ "#rrggbb" [--obszar x,y,szer,wys]')
    plik, hex_marki = argumenty
    cel = np.array([int(hex_marki.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)])
    piksele = np.asarray(Image.open(plik).convert("RGB"))
    if obszar:
        x, y, w, h = obszar
        piksele = piksele[y:y + h, x:x + w]
        wybrane = piksele.reshape(-1, 3)
    else:
        wszystkie = piksele.reshape(-1, 3)[::3]
        odleglosci = colour.difference.delta_E(lab(wszystkie), lab(cel), method="CIE 2000")
        wybrane = wszystkie[np.argsort(odleglosci)[: max(10, len(wszystkie) // 50)]]
    kolor = np.median(wybrane, axis=0)
    de = float(colour.difference.delta_E(lab(kolor), lab(cel), method="CIE 2000"))
    werdykt = "zgodny" if de <= 2 else "do sprawdzenia" if de <= 5 else "inny kolor"
    print("plik\tkolor_obrazu\tdE\twerdykt")
    print(f"{plik}\t#{int(kolor[0]):02x}{int(kolor[1]):02x}{int(kolor[2]):02x}\t{de:.2f}\t{werdykt}")
    sys.exit(0 if werdykt == "zgodny" else 1)


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/kolor-marki.py`
