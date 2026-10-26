# skill: python-lektor-openvoice
# danaco-id: danaco-id-0525
# program: python-lektor-openvoice
# plik: scripts/porownaj-barwe.py
"""Porównuje źródło, wzorzec i wynik zmiany barwy dwiema miarami: różnicą długości źródła i wyniku oraz medianą F0
(wysokość podstawowa głosu). Mediana F0 opisuje tylko część barwy; ostatecznie rozstrzyga odsłuch. Uruchamiaj
interpreterem z librosą (python-dzwiek). Kod 1, gdy długości różnią się o więcej niż 0,1 s.
Użycie: python-dzwiek porownaj-barwe.py ZRODLO.wav WZOR.wav WYNIK.wav"""
import sys

import librosa
import numpy as np

if len(sys.argv) != 4:
    sys.exit(2)
wyniki = {}
for nazwa, sciezka in zip(("zrodlo", "wzor", "wynik"), sys.argv[1:]):
    y, sr = librosa.load(sciezka, sr=22050, mono=True)
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=500, sr=sr)
    wyniki[nazwa] = (len(y) / sr, float(np.nanmedian(f0)))
    print(f"{nazwa}: dlugosc {wyniki[nazwa][0]:.3f} s, mediana F0 {wyniki[nazwa][1]:.1f} Hz")
roznica = abs(wyniki["zrodlo"][0] - wyniki["wynik"][0])
print(f"roznica dlugosci: {roznica:.3f} s")
print(f"odleglosc F0 wyniku od wzorca: {abs(wyniki['wynik'][1] - wyniki['wzor'][1]):.1f} Hz, od zrodla: {abs(wyniki['wynik'][1] - wyniki['zrodlo'][1]):.1f} Hz")
sys.exit(1 if roznica > 0.1 else 0)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
