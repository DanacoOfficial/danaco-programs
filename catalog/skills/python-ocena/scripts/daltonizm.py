#!/usr/bin/env python3
# skill: python-ocena | danaco-id: danaco-id-0985 | program: python-ocena | plik: scripts/daltonizm.py
"""Symulacja protanopii, deuteranopii i tritanopii (Viénot 1999) do plików PREFIKS_PROTAN.png itd.

Użycie: python-ocena daltonizm.py OBRAZ PREFIKS_WYNIKU. Obraz jest zamieniany na RGB (alfa przepada),
każda wada symulowana w pełnym nasileniu; skrypt wypisuje ścieżki trzech zapisanych plików.
"""
import sys

import numpy as np
from daltonlens import simulate
from PIL import Image


def main():
    if len(sys.argv) != 3:
        sys.exit("Użycie: python-ocena daltonizm.py OBRAZ PREFIKS_WYNIKU")
    obraz = np.array(Image.open(sys.argv[1]).convert("RGB"))
    symulator = simulate.Simulator_Vienot1999()
    for wada in (simulate.Deficiency.PROTAN, simulate.Deficiency.DEUTAN, simulate.Deficiency.TRITAN):
        wynik = symulator.simulate_cvd(obraz, wada, severity=1.0)
        sciezka = f"{sys.argv[2]}_{wada.name}.png"
        Image.fromarray(wynik).save(sciezka)
        print(sciezka)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
