# skill: sam3
# danaco-id: danaco-id-1167
# program: sam3
# plik: scripts/wytnij-obiekt.py
# Wycina obiekt ze zdjęcia maską sam3: zapisuje PNG z kanałem alfa. Maska sam3 ma twarde krawędzie 0/255,
# więc skrypt może ją zmiękczyć (piórko) albo zwęzić, gdy maska wychodzi poza obiekt.
# Wymaga numpy i Pillow: uruchamiaj przez python-dane.
# Użycie: python-dane wytnij-obiekt.py ZDJECIE MASKA.png WYNIK.png [--piorko 2] [--zwez 0]
import argparse
import sys

import numpy as np
from PIL import Image, ImageFilter


def main():
    parser = argparse.ArgumentParser(description="Wycięcie obiektu maską")
    parser.add_argument("zdjecie")
    parser.add_argument("maska")
    parser.add_argument("wynik")
    parser.add_argument("--piorko", type=float, default=0.0, help="promień rozmycia krawędzi w pikselach")
    parser.add_argument("--zwez", type=int, default=0, help="o ile pikseli zwęzić maskę (erozja)")
    argumenty = parser.parse_args()
    zdjecie = Image.open(argumenty.zdjecie).convert("RGB")
    maska = Image.open(argumenty.maska).convert("L")
    if maska.size != zdjecie.size:
        print(f"rozmiary zdjęcia {zdjecie.size} i maski {maska.size} różnią się", file=sys.stderr)
        return 1
    for _ in range(argumenty.zwez):
        maska = maska.filter(ImageFilter.MinFilter(3))
    if argumenty.piorko > 0:
        maska = maska.filter(ImageFilter.GaussianBlur(argumenty.piorko))
    wynik = zdjecie.convert("RGBA")
    wynik.putalpha(maska)
    wynik.save(argumenty.wynik)
    krycie = float((np.asarray(maska) > 127).mean())
    print(f"zapisano {argumenty.wynik} ({wynik.width}x{wynik.height}, krycie {100 * krycie:.1f}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sam3` · danaco-id-1167 · plik `scripts/wytnij-obiekt.py`
