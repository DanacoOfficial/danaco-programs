#!/usr/bin/env python3
# skill: csound
# danaco-id: danaco-id-0491
# program: csound
# plik: scripts/klik.py
"""Trzask na brzegu nuty: największy skok między próbkami na początku i końcu względem środka.

Użycie: python-dzwiek klik.py PLIK.wav [PLIK.wav …]   (WAV 16 bit mono)
Wynik bliski 1,0 oznacza brak trzasku; kilkanaście — wyraźny klik.
"""
import sys
import wave

import numpy as np


def main():
    if len(sys.argv) < 2:
        sys.exit("Użycie: klik.py PLIK.wav [PLIK.wav …]")
    for sciezka in sys.argv[1:]:
        with wave.open(sciezka) as plik:
            x = np.frombuffer(plik.readframes(plik.getnframes()), np.int16).astype(float) / 32768
        skoki = np.abs(np.diff(x))
        niezerowe = np.nonzero(x)[0]
        poczatek, koniec = niezerowe[0], niezerowe[-1]
        srodek = skoki[poczatek + 2000: koniec - 2000].max()
        brzeg = max(skoki[max(poczatek - 2, 0): poczatek + 300].max(), skoki[koniec - 300: koniec + 2].max())
        print(f"{sciezka}: skok na brzegu / skok w środku = {brzeg / srodek:.1f}  (≤ 1,0 = brak trzasku)")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csound` · danaco-id-0491 · plik `scripts/klik.py`
