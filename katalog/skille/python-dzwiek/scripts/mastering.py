#!/usr/bin/env python3
# skill: python-dzwiek
# danaco-id: danaco-id-0520
# program: python-dzwiek
# plik: scripts/mastering.py
"""Głośność do celu LUFS z limiterem i kontrolą true peak.

Użycie: python-dzwiek mastering.py WE WY [cel_LUFS=-14] [sufit_dBTP=-1]
Łańcuch: filtr górnoprzepustowy 30 Hz, wzmocnienie, Limiter (pedalboard), wzmocnienie końcowe, które
tylko ścisza, gdy true peak przekracza sufit minus 0,3 dB, i pomiar; do 12 iteracji, aż głośność
trafi w cel z dokładnością 0,2 LU. Limiter JUCE sam podnosi poziom o wartość progu, dlatego poziom
końcowy ustala dopiero pomiar po limiterze. Zapis 24 bit. Kod 1, gdy sufitu nie da się dotrzymać.
"""
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from pedalboard import Gain, HighpassFilter, Limiter, Pedalboard
from scipy.signal import resample_poly


def true_peak(x):
    return 20 * np.log10(np.max(np.abs(resample_poly(x, 4, 1, axis=1))) + 1e-12)


def main():
    if len(sys.argv) < 3:
        sys.exit("Użycie: mastering.py WE WY [cel_LUFS=-14] [sufit_dBTP=-1]")
    we, wy = sys.argv[1], sys.argv[2]
    cel = float(sys.argv[3]) if len(sys.argv) > 3 else -14.0
    sufit = float(sys.argv[4]) if len(sys.argv) > 4 else -1.0
    x, sr = sf.read(we, always_2d=True, dtype="float32")
    x = HighpassFilter(30)(x.T, sr)
    miernik = pyln.Meter(sr)
    przed = miernik.integrated_loudness(x.T)
    wzmocnienie = cel - przed
    for iteracja in range(1, 13):
        y = Pedalboard([Gain(wzmocnienie), Limiter(threshold_db=0.0, release_ms=80)])(x, sr)
        y = Gain(min(0.0, sufit - 0.3 - true_peak(y)))(y, sr)
        roznica = cel - miernik.integrated_loudness(y.T)
        if abs(roznica) < 0.2:
            break
        wzmocnienie += roznica
    po, tp = miernik.integrated_loudness(y.T), true_peak(y)
    print(f"przed {przed:.1f} LUFS -> po {po:.1f} LUFS, TP {tp:.2f} dBTP, "
          f"wzmocnienie {wzmocnienie:.1f} dB, iteracji {iteracja}")
    if tp > sufit:
        sys.exit("BŁĄD: true peak ponad sufitem")
    sf.write(wy, y.T, sr, subtype="PCM_24")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-dzwiek` · danaco-id-0520 · plik `scripts/mastering.py`
