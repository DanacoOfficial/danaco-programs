#!/usr/bin/env python3
# skill: demucs
# danaco-id: danaco-id-0493
# program: demucs
# plik: scripts/sdr.py
"""SDR (stosunek sygnału do zniekształceń) ścieżki wydzielonej względem znanego źródła.

Użycie: python-dzwiek sdr.py ZRODLO.wav WYDZIELONA.wav
Pliki muszą mieć tę samą częstotliwość; dłuższy jest przycinany do krótszego, stereo uśredniane
do mono. Orientacyjnie: powyżej 8 dB bardzo dobra separacja, 5–8 dB drobne przecieki, poniżej
4 dB słyszalne artefakty.
"""
import sys

import numpy as np
import soundfile as sf


def mono(sciezka):
    dane, czestotliwosc = sf.read(sciezka, always_2d=True, dtype="float64")
    return dane.mean(axis=1), czestotliwosc


def main():
    if len(sys.argv) != 3:
        sys.exit("Użycie: sdr.py ZRODLO.wav WYDZIELONA.wav")
    zrodlo, f1 = mono(sys.argv[1])
    wynik, f2 = mono(sys.argv[2])
    if f1 != f2:
        sys.exit(f"różne częstotliwości: {f1} i {f2} Hz")
    n = min(len(zrodlo), len(wynik))
    zrodlo, wynik = zrodlo[:n], wynik[:n]
    blad = np.sum((zrodlo - wynik) ** 2)
    print(f"SDR {10 * np.log10(np.sum(zrodlo ** 2) / max(blad, 1e-12)):.1f} dB")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `demucs` · danaco-id-0493 · plik `scripts/sdr.py`
