#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/korpus-pogorszen.py
"""Z katalogu dobrych obrazów robi zbiór wzorcowo słabych: rozmycia, szum, JPEG, powiększenie ze zmniejszenia, płaski kontrast.

Użycie: python-ocena korpus-pogorszen.py KATALOG_DOBRYCH KATALOG_WYNIKU [--max-bok 640]
Nazwy wyników: IDENTYFIKATOR__ostre.png (kopia wzorca) oraz IDENTYFIKATOR__rozmycie2, rozmycie5, szum25, jpeg8, powiekszone5x, plaski.
Służy do kalibracji progów na własnym materiale (scripts/kalibruj-progi.py, references/kalibracja.md).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

ROZSZERZENIA = (".png", ".jpg", ".jpeg", ".webp")


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    max_bok = 640
    if "--max-bok" in sys.argv:
        wartosc = sys.argv[sys.argv.index("--max-bok") + 1]
        argumenty.remove(wartosc)
        max_bok = int(wartosc)
    if len(argumenty) != 2:
        sys.exit("Użycie: python-ocena korpus-pogorszen.py KATALOG_DOBRYCH KATALOG_WYNIKU [--max-bok 640]")
    wejscie, wyjscie = argumenty
    os.makedirs(wyjscie, exist_ok=True)
    generator = np.random.default_rng(3)
    liczba = 0
    for nazwa in sorted(os.listdir(wejscie)):
        if not nazwa.lower().endswith(ROZSZERZENIA):
            continue
        id_obrazu = os.path.splitext(nazwa)[0]
        obraz = Image.open(os.path.join(wejscie, nazwa)).convert("RGB")
        obraz.thumbnail((max_bok, max_bok))
        obraz.save(f"{wyjscie}/{id_obrazu}__ostre.png")
        obraz.filter(ImageFilter.GaussianBlur(2)).save(f"{wyjscie}/{id_obrazu}__rozmycie2.png")
        obraz.filter(ImageFilter.GaussianBlur(5)).save(f"{wyjscie}/{id_obrazu}__rozmycie5.png")
        tablica = np.asarray(obraz).astype(float)
        zaszumiony = np.clip(tablica + generator.normal(0, 25, tablica.shape), 0, 255).astype("uint8")
        Image.fromarray(zaszumiony).save(f"{wyjscie}/{id_obrazu}__szum25.png")
        obraz.save(f"{wyjscie}/{id_obrazu}__jpeg8.jpg", quality=8)
        maly = obraz.resize((max(1, obraz.width // 5), max(1, obraz.height // 5)), Image.BILINEAR)
        maly.resize(obraz.size, Image.BILINEAR).save(f"{wyjscie}/{id_obrazu}__powiekszone5x.png")
        srednia = tablica.mean()
        Image.fromarray((srednia + (tablica - srednia) * 0.3).clip(0, 255).astype("uint8")).save(f"{wyjscie}/{id_obrazu}__plaski.png")
        liczba += 1
    print(f"{liczba} obrazów, {liczba * 7} plików w {wyjscie}")


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/korpus-pogorszen.py`
