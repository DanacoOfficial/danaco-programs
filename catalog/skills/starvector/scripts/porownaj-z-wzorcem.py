#!/usr/bin/env python3
# skill: starvector
# danaco-id: danaco-id-1302
# program: starvector
# plik: scripts/porownaj-z-wzorcem.py
"""Porównanie SVG z obrazem wzorcowym: porownaj-z-wzorcem.py WZORZEC.png WYNIK.svg [WYNIK2.svg ...]

Dla każdego SVG wypisuje (TSV): SSIM i odsetek różnych pikseli renderu 256 px względem wzorca,
liczbę elementów i bajty. Uruchamiaj interpreterem obraz/ocena (numpy, Pillow, scikit-image);
render robi rsvg-convert na białym tle.
"""
import io
import re
import subprocess
import sys

import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity

ROZMIAR = 256
PROG_ROZNICY = 40
ELEMENTY = re.compile(r"<(path|rect|circle|ellipse|polygon|line|polyline)\b")


def wczytaj_wzorzec(sciezka):
    obraz = Image.open(sciezka).convert("RGB").resize((ROZMIAR, ROZMIAR))
    return np.asarray(obraz, dtype=np.float32)


def renderuj(sciezka):
    wynik = subprocess.run(
        ["rsvg-convert", "-w", str(ROZMIAR), "-h", str(ROZMIAR), "-b", "white", sciezka],
        capture_output=True,
    )
    if wynik.returncode != 0:
        return None
    return np.asarray(Image.open(io.BytesIO(wynik.stdout)).convert("RGB"), dtype=np.float32)


def main():
    if len(sys.argv) < 3:
        print("użycie: porownaj-z-wzorcem.py WZORZEC.png WYNIK.svg [...]", file=sys.stderr)
        return 2
    wzorzec = wczytaj_wzorzec(sys.argv[1])
    kod = 0
    print("plik\tssim\troznice_pikseli_proc\telementy\tbajty")
    for sciezka in sys.argv[2:]:
        svg = open(sciezka, encoding="utf-8").read()
        render = renderuj(sciezka)
        if render is None:
            print(f"{sciezka}\tBLAD_RENDERU\t-\t-\t{len(svg.encode())}")
            kod = 1
            continue
        ssim = structural_similarity(wzorzec, render, channel_axis=2, data_range=255)
        rozne = float((np.abs(wzorzec - render).max(axis=2) > PROG_ROZNICY).mean() * 100)
        print(f"{sciezka}\t{ssim:.3f}\t{rozne:.1f}\t{len(ELEMENTY.findall(svg))}\t{len(svg.encode())}")
    return kod


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `starvector` · danaco-id-1302 · plik `scripts/porownaj-z-wzorcem.py`
