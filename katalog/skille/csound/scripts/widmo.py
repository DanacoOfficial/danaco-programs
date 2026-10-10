#!/usr/bin/env python3
# skill: csound
# danaco-id: danaco-id-0491
# program: csound
# plik: scripts/widmo.py
"""Energia aliasingu: część energii poza harmonicznymi częstotliwości podstawowej, w dB.

Użycie: python-dzwiek widmo.py F0 PLIK.wav [PLIK.wav …]
Analizuje 1 s od 0,1 s nagrania (pierwszy kanał), oknem Hanninga; harmoniczne to prążki ±3 Hz
wokół wielokrotności F0. Wypisuje też szczyt w dBFS. Czyta WAV 16 i 32 bit całkowite.
"""
import sys
import wave

import numpy as np


def czytaj(sciezka):
    with wave.open(sciezka) as plik:
        n, czestotliwosc = plik.getnframes(), plik.getframerate()
        kanaly, szerokosc = plik.getnchannels(), plik.getsampwidth()
        typ = {2: np.int16, 4: np.int32}[szerokosc]
        x = np.frombuffer(plik.readframes(n), dtype=typ).astype(float)
    return x.reshape(-1, kanaly)[:, 0] / (2 ** (8 * szerokosc - 1)), czestotliwosc


def main():
    if len(sys.argv) < 3:
        sys.exit("Użycie: widmo.py F0 PLIK.wav [PLIK.wav …]")
    f0 = float(sys.argv[1])
    for sciezka in sys.argv[2:]:
        x, czestotliwosc = czytaj(sciezka)
        x = x[czestotliwosc // 10: czestotliwosc // 10 + czestotliwosc]
        widmo = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
        f = np.fft.rfftfreq(len(x), 1 / czestotliwosc)
        harmoniczne = np.zeros_like(widmo, bool)
        for k in range(1, int(czestotliwosc / 2 / f0) + 1):
            harmoniczne |= np.abs(f - k * f0) < 3
        poza = 10 * np.log10(widmo[~harmoniczne].sum() / widmo.sum())
        print(f"{sciezka}: energia poza harmonicznymi {poza:.1f} dB, szczyt {20 * np.log10(np.abs(x).max()):.2f} dBFS")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csound` · danaco-id-0491 · plik `scripts/widmo.py`
