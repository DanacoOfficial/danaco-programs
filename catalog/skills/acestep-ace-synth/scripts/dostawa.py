#!/usr/bin/env python3
# skill: acestep-ace-synth
# danaco-id: danaco-id-0477
# program: acestep-ace-synth
# plik: scripts/dostawa.py
"""Mastering utworu do celu dostawy z kontrolą wyniku.

Użycie: python-dzwiek dostawa.py UTWOR.wav CEL [WYNIK.wav]
CEL: siec (-14 LUFS, sufit -1 dBTP), film (-23 LUFS, -1 dBTP), podklad (-22 LUFS, -1,5 dBTP pod lektorem)
albo LUFS,SUFIT (np. -16,-1). Łańcuch: filtr 30 Hz, wzmocnienie, limiter, korekta po pomiarze (limiter sam podnosi poziom,
więc poziom końcowy ustala dopiero pomiar po nim). Zapis 24 bit. Kod 1, gdy cel lub sufit nie zostały dotrzymane.
"""
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from pedalboard import Gain, HighpassFilter, Limiter, Pedalboard
from scipy.signal import resample_poly

CELE = {"siec": (-14.0, -1.0), "film": (-23.0, -1.0), "podklad": (-22.0, -1.5)}
TOLERANCJA_LU = 0.2
MAKS_ITERACJI = 16


def true_peak(x):
    return float(20 * np.log10(np.max(np.abs(resample_poly(x, 4, 1, axis=1))) + 1e-12))


def cel_i_sufit(opis):
    if opis in CELE:
        return CELE[opis]
    if "," in opis:
        lufs, sufit = opis.split(",")
        return float(lufs), float(sufit)
    sys.exit(f"Nieznany cel: {opis}")


def main():
    if len(sys.argv) < 3:
        sys.exit("Użycie: dostawa.py UTWOR.wav CEL [WYNIK.wav]")
    we, opis = sys.argv[1], sys.argv[2]
    wy = sys.argv[3] if len(sys.argv) > 3 else we.rsplit(".", 1)[0] + "-master.wav"
    cel, sufit = cel_i_sufit(opis)
    dane, sr = sf.read(we, dtype="float64", always_2d=True)
    miernik = pyln.Meter(sr)
    przed = miernik.integrated_loudness(dane)
    wzmocnienie = cel - przed
    prog = sufit - 0.3
    wynik = dane
    for _ in range(MAKS_ITERACJI):
        lancuch = Pedalboard([HighpassFilter(30), Gain(wzmocnienie), Limiter(threshold_db=prog, release_ms=100)])
        wynik = lancuch(dane.T.astype(np.float32), sr).T.astype(np.float64)
        zmierzone = miernik.integrated_loudness(wynik)
        tp = true_peak(wynik.T)
        if tp > sufit - 0.1:
            prog -= tp - (sufit - 0.1)
        elif abs(zmierzone - cel) <= TOLERANCJA_LU:
            break
        wzmocnienie += cel - zmierzone
    tp = true_peak(wynik.T)
    if tp > sufit - 0.1:
        wynik = wynik * 10 ** ((sufit - 0.1 - tp) / 20)
        tp = true_peak(wynik.T)
    sf.write(wy, wynik, sr, subtype="PCM_24")
    lufs = miernik.integrated_loudness(wynik)
    obciete = int((np.abs(wynik) >= 0.999).sum())
    print(f"przed {przed:.1f} LUFS, po {lufs:.1f} LUFS, true peak {tp:.2f} dBTP, obciete {obciete}, zapis {wy}")
    zle = []
    if abs(lufs - cel) > 1:
        zle.append("głośność poza celem ±1 LU")
    if tp > sufit:
        zle.append("true peak ponad sufitem")
    if obciete:
        zle.append("są próbki obcięte")
    print("ZGODNY" if not zle else "NIEZGODNY: " + "; ".join(zle))
    sys.exit(1 if zle else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `acestep-ace-synth` · danaco-id-0477 · plik `scripts/dostawa.py`
