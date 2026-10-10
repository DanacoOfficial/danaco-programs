# skill: blender
# danaco-id: danaco-id-0006
# program: blender
# plik: scripts/porownaj-probki.py
#
# Błąd każdego renderu z serii poziomy-probek.py względem wzorca (najwyższy poziom z odszumianiem):
# RMSE w skali 0-255 i odsetek pikseli różniących się o więcej niż 8 poziomów. Czas bierze z pliku
# czasy-probek.tsv (kolumny: próbki, tryb, sekundy), jeśli istnieje.
# Użycie: python-ocena porownaj-probki.py KATALOG [czasy-probek.tsv]
import glob
import os
import sys

import numpy as np
from PIL import Image

kat = sys.argv[1]
czasy = {}
if len(sys.argv) > 2 and os.path.exists(sys.argv[2]):
    for w in open(sys.argv[2]):
        k = w.rstrip("\n").split("\t")
        if len(k) == 3:
            czasy[(int(k[0]), k[1])] = k[2]
pliki = sorted(glob.glob(os.path.join(kat, "p*-*.png")))
wzorzec = sorted(f for f in pliki if f.endswith("-odszum.png"))[-1]
ref = np.asarray(Image.open(wzorzec).convert("RGB"), dtype=np.float32)
print("probki\ttryb\tczas_s\trmse\tpiksele_gt8_%")
for f in pliki:
    p, tryb = os.path.basename(f)[1:-4].split("-")
    obraz = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32)
    r = np.sqrt(np.mean((obraz - ref) ** 2))
    gt = (np.abs(obraz - ref).max(axis=2) > 8).mean() * 100
    print(f"{int(p)}\t{tryb}\t{czasy.get((int(p), tryb), '-')}\t{r:.2f}\t{gt:.1f}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender` · danaco-id-0006 · plik `scripts/porownaj-probki.py`
