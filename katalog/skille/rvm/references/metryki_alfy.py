#!/usr/bin/env python3
"""Metryki jakosci masek alfa RVM (sekwencje PNG).
Uzycie: python metryki_alfy.py KATALOG_REFERENCYJNY KATALOG [KATALOG ...]
Interpreter: /danaco-nexus/danaco-programs/wideo/python-wideo/srodowisko/bin/python (numpy + Pillow).
Wypisuje: pokrycie (alfa>0.5), udzial pikseli polprzezroczystych, migotanie
(srednia |alfa_t+1 - alfa_t|), MAE i IoU wzgledem katalogu referencyjnego."""
import sys, glob
import numpy as np
from PIL import Image


def wczytaj(katalog):
    pliki = sorted(glob.glob(katalog + '/*.png'))
    if not pliki:
        sys.exit(f'brak plikow PNG w {katalog}')
    return np.stack([np.asarray(Image.open(f).convert('L'), dtype=np.float32) / 255 for f in pliki])


ref = wczytaj(sys.argv[1])
for katalog in sys.argv[2:]:
    a = wczytaj(katalog)
    n = min(len(a), len(ref))
    a, r = a[:n], ref[:n]
    polprzezr = ((a > 0.02) & (a < 0.98)).mean() * 100
    pokrycie = (a > 0.5).mean() * 100
    migotanie = np.abs(np.diff(a, axis=0)).mean() * 1000 if n > 1 else 0.0
    mae = np.abs(a - r).mean() * 1000
    przec = ((a > 0.5) & (r > 0.5)).sum()
    suma = ((a > 0.5) | (r > 0.5)).sum()
    iou = przec / suma if suma else 1.0
    print(f'{katalog:12s} klatek={n} pokrycie={pokrycie:5.2f}% polprzezr={polprzezr:5.2f}% '
          f'migotanie={migotanie:5.2f}e-3 MAE_vs_ref={mae:5.2f}e-3 IoU={iou:.4f}')
