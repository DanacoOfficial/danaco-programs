# skill: sam3
# danaco-id: danaco-id-1167
# program: sam3
# plik: scripts/kontrola-masek.py
# Kontrola sekwencji masek z sam3: dla każdej klatki ramka obiektu i udział maski w kadrze; ostrzega o skokach udziału
# (zgubienie obiektu albo przeciek na tło) i o klatkach z pustą maską. Wymaga numpy i Pillow: uruchamiaj przez python-dane.
# Użycie: python-dane kontrola-masek.py KATALOG_MASEK [--skok 0.5]
#   --skok: największa dopuszczalna zmiana udziału między sąsiednimi klatkami jako ułamek poprzedniego (domyślnie 0,5).
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def main():
    parser = argparse.ArgumentParser(description="Kontrola masek sam3")
    parser.add_argument("katalog")
    parser.add_argument("--skok", type=float, default=0.5)
    argumenty = parser.parse_args()
    pliki = sorted(Path(argumenty.katalog).glob("*.png"))
    if not pliki:
        print("brak masek w katalogu", file=sys.stderr)
        return 1
    poprzedni = None
    uwagi = 0
    for plik in pliki:
        maska = np.asarray(Image.open(plik).convert("L")) > 127
        udzial = float(maska.mean())
        if maska.any():
            wiersze, kolumny = np.where(maska)
            ramka = f"{kolumny.max() - kolumny.min() + 1}x{wiersze.max() - wiersze.min() + 1}+{kolumny.min()}+{wiersze.min()}"
        else:
            ramka = "pusta"
        znak = ""
        if udzial == 0:
            znak = "  PUSTA MASKA"
        elif poprzedni and abs(udzial - poprzedni) / poprzedni > argumenty.skok:
            znak = "  SKOK UDZIAŁU"
        if znak:
            uwagi += 1
        print(f"{plik.name} udział {100 * udzial:.1f}% ramka {ramka}{znak}")
        poprzedni = udzial if udzial > 0 else poprzedni
    print(f"klatek: {len(pliki)}, uwag: {uwagi}")
    return 1 if uwagi else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sam3` · danaco-id-1167 · plik `scripts/kontrola-masek.py`
