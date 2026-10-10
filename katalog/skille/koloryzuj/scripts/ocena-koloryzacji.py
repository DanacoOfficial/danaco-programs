#!/usr/bin/env python3
# skill: koloryzuj
# danaco-id: danaco-id-0975
# program: koloryzuj
# plik: scripts/ocena-koloryzacji.py
"""Porównuje koloryzację z kolorowym wzorcem: barwność Haslera-Süsstrunka, ΔE2000 i różnica jasności L."""
import sys

import numpy as np
from PIL import Image
from skimage.color import deltaE_ciede2000, rgb2lab


def wczytaj(sciezka, rozmiar=None):
    obraz = Image.open(sciezka).convert("RGB")
    if rozmiar and obraz.size != rozmiar:
        obraz = obraz.resize(rozmiar)
    return np.asarray(obraz, dtype=float) / 255


def barwnosc(rgb):
    r, g, b = (rgb[..., i] * 255 for i in range(3))
    rg = r - g
    yb = 0.5 * (r + g) - b
    return np.hypot(rg.std(), yb.std()) + 0.3 * np.hypot(rg.mean(), yb.mean())


def main():
    if len(sys.argv) != 3:
        sys.exit("Użycie: python-ocena ocena-koloryzacji.py WZORZEC_KOLOROWY.png WYNIK.png")
    wzorzec = Image.open(sys.argv[1])
    o = wczytaj(sys.argv[1])
    w = wczytaj(sys.argv[2], wzorzec.size)
    lab_o, lab_w = rgb2lab(o), rgb2lab(w)
    de = deltaE_ciede2000(lab_o, lab_w)
    roznica_l = np.abs(lab_o[..., 0] - lab_w[..., 0]).mean()
    print(f"barwnosc wzorzec={barwnosc(o):.1f} wynik={barwnosc(w):.1f}")
    print(f"dE2000 srednia={de.mean():.1f} mediana={np.median(de):.1f}")
    print(f"L_roznica={roznica_l:.2f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `koloryzuj` · danaco-id-0975 · plik `scripts/ocena-koloryzacji.py`
