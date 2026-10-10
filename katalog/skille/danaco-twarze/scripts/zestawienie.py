# skill: danaco-twarze · danaco-id: danaco-id-0098 · program: danaco-twarze · plik: scripts/zestawienie.py
"""Składa obrazy obok siebie w jednej wysokości (przed i po, warianty mieszania) do oceny wzrokowej.

Użycie: danaco-twarze zestawienie.py WYJŚCIE.jpg OBRAZ... [--wysokosc 512]
Pod każdym obrazem dopisuje nazwę pliku. Wypisuje rozmiar zestawienia.
"""
import argparse
import os

import cv2
import numpy as np


def main():
    p = argparse.ArgumentParser()
    p.add_argument("wyjscie")
    p.add_argument("obrazy", nargs="+")
    p.add_argument("--wysokosc", type=int, default=512)
    a = p.parse_args()
    kafle = []
    for sciezka in a.obrazy:
        obraz = cv2.imread(sciezka, cv2.IMREAD_COLOR)
        szer = round(obraz.shape[1] * a.wysokosc / obraz.shape[0])
        obraz = cv2.resize(obraz, (szer, a.wysokosc), interpolation=cv2.INTER_CUBIC)
        pasek = np.full((28, szer, 3), 255, np.uint8)
        cv2.putText(pasek, os.path.basename(sciezka)[:40], (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
        kafle.append(np.vstack([obraz, pasek]))
    wynik = np.hstack(kafle)
    cv2.imwrite(a.wyjscie, wynik, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f"zestawienie {wynik.shape[1]}x{wynik.shape[0]}")


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-twarze` · danaco-id-0098 · plik `scripts/zestawienie.py`
