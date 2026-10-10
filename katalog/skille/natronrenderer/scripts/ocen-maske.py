# skill: natronrenderer
# danaco-id: danaco-id-1123
# program: NatronRenderer
# plik: scripts/ocen-maske.py
# Ocena maski z keyingu wobec maski prawdziwej oraz resztkowego przelania zieleni.
# Wymaga numpy i Pillow: uruchamiaj przez python-dane.
# Użycie: python-dane ocen-maske.py WYNIK_RGBA.png MASKA_PRAWDZIWA.png
import sys

import numpy as np
from PIL import Image


def main():
    wynik = np.asarray(Image.open(sys.argv[1]).convert("RGBA"), np.float32) / 255
    alfa = wynik[..., 3]
    prawdziwa = np.asarray(Image.open(sys.argv[2]).convert("L"), np.float32) / 255
    krawedz = (prawdziwa > 0.02) & (prawdziwa < 0.98)
    wnetrze = prawdziwa >= 0.98
    tlo = prawdziwa <= 0.02
    r, g, b = wynik[..., 0], wynik[..., 1], wynik[..., 2]
    widoczne = alfa > 0.2
    przelanie = np.clip(g - np.maximum(r, b), 0, None)[widoczne & ~tlo]
    blad = np.abs(alfa - prawdziwa)
    print(
        f"MAE alfy {blad.mean():.4f} | krawędź {blad[krawedz].mean():.4f} | "
        f"tło resztkowe {100 * (alfa[tlo] > 0.05).mean():.2f}% | "
        f"dziury w postaci {100 * (alfa[wnetrze] < 0.95).mean():.2f}% | "
        f"przelanie zieleni {przelanie.mean():.4f}"
    )


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `natronrenderer` · danaco-id-1123 · plik `scripts/ocen-maske.py`
