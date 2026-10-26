#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/kontrast-napisu.py
"""Kontrast WCAG napisu z tłem w ramce obrazu: kolor tła to mediana ramki, kolor napisu to skrajny piksel jasności.

Użycie: python-ocena kontrast-napisu.py OBRAZ x,y,szer,wys [x,y,szer,wys …]
Wynik TSV: ramka, kontrast, werdykt. Progi: 4,5 tekst zwykły, 3,0 nagłówek od 24 px, poniżej 3,0 odpada (references/ocena-ekranow.md).
Kod wyjścia: 0 wszystkie ramki co najmniej 4,5, 1 któraś niżej, 2 błąd użycia.
"""
import importlib.util
import os
import sys

import numpy as np
from PIL import Image

SCIEZKA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ocena-ekranu.py")
specyfikacja = importlib.util.spec_from_file_location("ocena_ekranu", SCIEZKA)
ocena_ekranu = importlib.util.module_from_spec(specyfikacja)
specyfikacja.loader.exec_module(ocena_ekranu)


def main():
    if len(sys.argv) < 3:
        sys.exit("Użycie: python-ocena kontrast-napisu.py OBRAZ x,y,szer,wys [x,y,szer,wys …]")
    rgb = np.asarray(Image.open(sys.argv[1]).convert("RGB"))
    kod = 0
    print("ramka\tkontrast\twerdykt")
    for opis in sys.argv[2:]:
        ramka = [int(x) for x in opis.split(",")]
        kontrast = ocena_ekranu.kontrast_ramki(rgb, ramka)
        if kontrast is None:
            sys.exit(f"ramka {opis} poza obrazem")
        werdykt = "dobry" if kontrast >= 4.5 else "tylko nagłówek" if kontrast >= 3.0 else "odpada"
        kod = 1 if kontrast < 4.5 else kod
        print(f"{opis}\t{kontrast:.2f}\t{werdykt}")
    sys.exit(kod)


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/kontrast-napisu.py`
