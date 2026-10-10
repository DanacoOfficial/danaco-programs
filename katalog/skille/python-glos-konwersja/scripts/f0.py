# skill: python-glos-konwersja
# danaco-id: danaco-id-0521
# program: python-glos-konwersja
# plik: scripts/f0.py
"""Mediana wysokości głosu (F0, librosa.pyin) w nagraniu źródłowym, próbce celu i wyniku konwersji.

Użycie: python-glos-konwersja f0.py ZRODLO.wav PROBKA.wav WYNIK.wav
Wypisuje mediany F0 w Hz i werdykt blizej-celu albo blizej-zrodla: po udanej konwersji wysokość
wyniku jest bliżej próbki głosu docelowego niż źródła.
"""
import sys

import librosa
import numpy as np


def mediana_f0(sciezka):
    y, sr = librosa.load(sciezka, sr=16000)
    f, _, _ = librosa.pyin(y, fmin=60, fmax=400, sr=sr)
    return float(np.nanmedian(f))


zrodlo, cel, wynik = (mediana_f0(p) for p in sys.argv[1:4])
print(f"f0 zrodlo {zrodlo:.0f} cel {cel:.0f} wynik {wynik:.0f}")
print("blizej-celu" if abs(wynik - cel) < abs(zrodlo - cel) else "blizej-zrodla")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-glos-konwersja` · danaco-id-0521 · plik `scripts/f0.py`
