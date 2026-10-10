#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/paleta-cvd.py
"""Najmniejsza różnica barw ΔE2000 między parami kolorów palety dla widzenia typowego i po symulacji daltonizmu.

Użycie: python-ocena paleta-cvd.py "#d62728" "#2ca02c" "#1f77b4" …   (kolory hex; kolejność dowolna)
Wynik TSV: widzenie, min_dE, para_najgorsza, werdykt. Progi (zmierzone, references/progi.md): dE ≥ 10 dobre (poziom palety Okabe-Ito), 7–10 uwaga, < 7 odpada.
Kod wyjścia: 0 wszystkie widzenia co najmniej 7, 1 któreś poniżej 7, 2 błąd użycia.
"""
import itertools
import sys

import colour
import numpy as np
from daltonlens import simulate

PROG_DOBRY = 10.0
PROG_ODPADA = 7.0
WADY = [("typowe", None), ("protanopia", simulate.Deficiency.PROTAN), ("deuteranopia", simulate.Deficiency.DEUTAN),
        ("tritanopia", simulate.Deficiency.TRITAN)]


def na_rgb(kolor):
    kolor = kolor.lstrip("#")
    if len(kolor) != 6:
        sys.exit(f"kolor '{kolor}': oczekiwano sześciu znaków hex")
    return np.array([int(kolor[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.uint8)


def lab(rgb_uint8):
    xyz = colour.sRGB_to_XYZ(rgb_uint8 / 255.0)
    return colour.XYZ_to_Lab(xyz)


def najmniejsza_roznica(kolory):
    najgorsza = (1e9, None)
    for (i, a), (j, b) in itertools.combinations(enumerate(kolory), 2):
        d = float(colour.difference.delta_E(lab(a), lab(b), method="CIE 2000"))
        if d < najgorsza[0]:
            najgorsza = (d, (i, j))
    return najgorsza


def main():
    hexy = [a for a in sys.argv[1:] if not a.startswith("-")]
    if len(hexy) < 2:
        sys.exit('Użycie: python-ocena paleta-cvd.py "#rrggbb" "#rrggbb" …')
    kolory = [na_rgb(h) for h in hexy]
    symulator = simulate.Simulator_Machado2009()
    kod = 0
    print("widzenie\tmin_dE\tnajgorsza_para\twerdykt")
    for nazwa, wada in WADY:
        if wada is None:
            widziane = kolory
        else:
            obraz = np.array(kolory, dtype=np.uint8).reshape(1, -1, 3)
            widziane = list(symulator.simulate_cvd(obraz, wada, severity=1.0).reshape(-1, 3))
        d, (i, j) = najmniejsza_roznica(widziane)
        werdykt = "dobre" if d >= PROG_DOBRY else "uwaga" if d >= PROG_ODPADA else "odpada"
        kod = 1 if d < PROG_ODPADA else kod
        print(f"{nazwa}\t{d:.1f}\t{hexy[i]} {hexy[j]}\t{werdykt}")
    sys.exit(kod)


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/paleta-cvd.py`
