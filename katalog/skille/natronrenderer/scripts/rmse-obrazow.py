# skill: natronrenderer
# danaco-id: danaco-id-1123
# program: NatronRenderer
# plik: scripts/rmse-obrazow.py
# Porównanie dwóch obrazów tej samej wielkości: RMSE i średnie kanałów RGB.
# Wymaga numpy i Pillow: uruchamiaj przez python-dane. Kod wyjścia 1, gdy rozmiary się różnią.
# Użycie: python-dane rmse-obrazow.py OBRAZ_A.png OBRAZ_B.png
import sys

import numpy as np
from PIL import Image


def main():
    a = np.asarray(Image.open(sys.argv[1]).convert("RGB"), float)
    b = np.asarray(Image.open(sys.argv[2]).convert("RGB"), float)
    if a.shape != b.shape:
        print(f"różne rozmiary: {a.shape} i {b.shape}", file=sys.stderr)
        return 1
    rmse = float(np.sqrt(((a - b) ** 2).mean()))
    print(f"RMSE {rmse:.2f} | średnie RGB A {a.reshape(-1, 3).mean(0).round(0)} B {b.reshape(-1, 3).mean(0).round(0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `natronrenderer` · danaco-id-1123 · plik `scripts/rmse-obrazow.py`
