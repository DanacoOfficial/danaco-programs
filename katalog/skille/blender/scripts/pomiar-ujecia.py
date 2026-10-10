# skill: blender
# danaco-id: danaco-id-0006
# program: blender
# plik: scripts/pomiar-ujecia.py
#
# Miary techniczne renderu produktu (uruchamiane przez python-ocena): przepalenia (luminancja powyżej 0,97; nasycona barwa tła z jednym kanałem na 255 nie jest przepaleniem), zaczernienia, rozstęp
# jasności, szum w płaskim polu tła oraz spokój krawędzi kadru (udział produktu przy brzegu).
# Werdykt wg progów z references/ocena-i-wybor.md: przepalone < 0,5%, zaczernione < 3%,
# rozstęp p1-p99 >= 0,45, szum tła < 1,5%.
# Użycie: python-ocena pomiar-ujecia.py render1.png render2.png ...
import sys

import numpy as np
from PIL import Image


def miary(sciezka):
    obraz = np.asarray(Image.open(sciezka).convert("RGB"), dtype=np.float32) / 255.0
    luma = obraz @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    p1, p99 = np.percentile(luma, [1, 99])
    przepalone = float((luma > 0.97).mean() * 100)
    czarne = float((luma < 0.02).mean() * 100)
    h, w = luma.shape
    # Pole tła: lewy górny róg 6% x 6%; szum to odchylenie po odjęciu gładkiego gradientu (płaszczyzny).
    pole = luma[int(h * 0.02):int(h * 0.02) + int(h * 0.06), int(w * 0.02):int(w * 0.02) + int(w * 0.06)]
    yy, xx = np.mgrid[0:pole.shape[0], 0:pole.shape[1]]
    A = np.c_[xx.ravel(), yy.ravel(), np.ones(pole.size)]
    wsp, *_ = np.linalg.lstsq(A, pole.ravel(), rcond=None)
    szum = float(np.std(pole.ravel() - A @ wsp) * 100)
    tlo = np.median(np.concatenate([luma[:, :4].ravel(), luma[:, -4:].ravel(), luma[:4].ravel()]))
    odchylone = np.abs(luma - tlo) > 0.12
    brzeg = np.zeros_like(odchylone)
    m = max(2, int(0.02 * min(h, w)))
    brzeg[:m] = brzeg[-m:] = True
    brzeg[:, :m] = brzeg[:, -m:] = True
    dotyka = float((odchylone & brzeg).sum() / max(odchylone.sum(), 1) * 100)
    rozstep = float(p99 - p1)
    wady = []
    if przepalone >= 0.5:
        wady.append("przepalenia")
    if czarne >= 3.0:
        wady.append("zaczernienia")
    if rozstep < 0.45:
        wady.append("płasko")
    if szum >= 1.5:
        wady.append("szum")
    return (sciezka, f"{przepalone:.2f}", f"{czarne:.2f}", f"{rozstep:.2f}", f"{szum:.2f}", f"{dotyka:.1f}",
            ",".join(wady) or "-")


print("plik\tprzepalone_%\tczarne_%\trozstep\tszum_tla_%\tdotyka_brzegu_%\twady")
for p in sys.argv[1:]:
    print("\t".join(miary(p)))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender` · danaco-id-0006 · plik `scripts/pomiar-ujecia.py`
