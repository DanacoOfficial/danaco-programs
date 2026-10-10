#!/usr/bin/env python3
# skill: acestep-ace-synth
# danaco-id: danaco-id-0477
# program: acestep-ace-synth
# plik: scripts/widmo.py
"""Miary techniczne wariantu muzyki: głośność, true peak, próbki obcięte, widmo, cisza na końcu, korelacja kanałów.

Użycie: python-dzwiek widmo.py PLIK.wav [PLIK.wav …]
Wiersze TSV: plik, lufs, true_peak_dbtp (nadpróbkowanie 4x), obciete (|x| >= 0,999), basy_proc (<250 Hz),
srodek_proc (250 Hz–4 kHz), gory_proc (>4 kHz), krawedz_hz (95% energii), cisza_konca_s (sekundy na końcu poniżej -50 dBFS),
korelacja_lr.
"""
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly, welch


def miary(sciezka):
    x, sr = sf.read(sciezka, always_2d=True)
    mono = x.mean(axis=1)
    f, p = welch(mono, fs=sr, nperseg=8192)
    suma = p.sum()
    basy = p[f < 250].sum() / suma
    srodek = p[(f >= 250) & (f < 4000)].sum() / suma
    gory = p[f >= 4000].sum() / suma
    krawedz = f[np.searchsorted(np.cumsum(p) / suma, 0.95)]
    okno = int(0.05 * sr)
    rms = np.sqrt((mono[: len(mono) // okno * okno].reshape(-1, okno) ** 2).mean(axis=1))
    glosne = np.where(20 * np.log10(np.maximum(rms, 1e-9)) > -50)[0]
    cisza = (len(rms) - 1 - glosne[-1]) * 0.05 if len(glosne) else len(rms) * 0.05
    korelacja = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]) if x.shape[1] > 1 else 1.0
    lufs = pyln.Meter(sr).integrated_loudness(x)
    tp = 20 * np.log10(np.max(np.abs(resample_poly(x, 4, 1, axis=0))) + 1e-12)
    obciete = int((np.abs(x) >= 0.999).sum())
    return [sciezka, f"{lufs:.1f}", f"{tp:.2f}", str(obciete), f"{100 * basy:.1f}", f"{100 * srodek:.1f}", f"{100 * gory:.1f}", f"{krawedz:.0f}", f"{cisza:.2f}", f"{korelacja:.2f}"]


def main():
    if len(sys.argv) < 2:
        sys.exit("Użycie: widmo.py PLIK.wav [PLIK.wav …]")
    print("plik\tlufs\ttrue_peak\tobciete\tbasy_proc\tsrodek_proc\tgory_proc\tkrawedz_hz\tcisza_konca_s\tkorelacja_lr")
    for sciezka in sys.argv[1:]:
        print("\t".join(miary(sciezka)))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `acestep-ace-synth` · danaco-id-0477 · plik `scripts/widmo.py`
