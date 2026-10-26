#!/usr/bin/env python3
# skill: python-lektor-voxcpm
# danaco-id: danaco-id-0526
# program: python-lektor-voxcpm
# plik: scripts/dostawa_mowy.py
"""Mastering lektora do celu dostawy z eksportem formatów i kontrolą każdego pliku.

Użycie (środowisko python-dzwiek): dostawa_mowy.py LEKTOR.wav CEL BAZA [wav,mp3,opus]
CEL: siec (-16 LUFS, sufit -1,5 dBTP), nadawanie (-23 LUFS, sufit -1 dBTP) albo LUFS;SUFIT (np. -19;-1.5).
Łańcuch: filtr górnoprzepustowy 60 Hz, wzmocnienie, limiter, korekta po pomiarze (limiter sam podnosi poziom, więc poziom
końcowy ustala dopiero pomiar po nim). Wynik BAZA.wav (24 bit), potem BAZA.mp3 (128 kb/s) i BAZA.opus (64 kb/s) z ffmpeg.
Każdy plik jest dekodowany i mierzony; formaty stratne mają tolerancję 0,5 dB sufitu true peak. Kod 1, gdy cel lub sufit
nie zostały dotrzymane.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from pedalboard import Gain, HighpassFilter, Limiter, Pedalboard
from scipy.signal import resample_poly

CELE = {"siec": (-16.0, -1.5), "nadawanie": (-23.0, -1.0)}
TOLERANCJA_LU = 0.2
TOLERANCJA_STRATNE_DB = 0.5
MAKS_ITERACJI = 16
KODEKI = {
    "mp3": ["-c:a", "libmp3lame", "-b:a", "128k"],
    "opus": ["-c:a", "libopus", "-b:a", "64k", "-application", "audio"],
}


def true_peak(x):
    return float(20 * np.log10(np.max(np.abs(resample_poly(x, 4, 1, axis=0))) + 1e-12))


def cel_i_sufit(opis):
    if opis in CELE:
        return CELE[opis]
    if opis.count(";") == 1:
        lufs, sufit = opis.split(";")
        return float(lufs), float(sufit)
    sys.exit(f"Nieznany cel: {opis}")


def master(we, cel, sufit):
    dane, sr = sf.read(we, dtype="float64", always_2d=True)
    miernik = pyln.Meter(sr)
    wzmocnienie = cel - miernik.integrated_loudness(dane)
    prog = sufit - 0.3
    wynik = dane
    for _ in range(MAKS_ITERACJI):
        lancuch = Pedalboard([HighpassFilter(60), Gain(wzmocnienie), Limiter(threshold_db=prog, release_ms=100)])
        wynik = lancuch(dane.T.astype(np.float32), sr).T.astype(np.float64)
        zmierzone = miernik.integrated_loudness(wynik)
        tp = true_peak(wynik)
        if tp > sufit - 0.1:
            prog -= tp - (sufit - 0.1)
        elif abs(zmierzone - cel) <= TOLERANCJA_LU:
            break
        wzmocnienie += cel - zmierzone
    tp = true_peak(wynik)
    if tp > sufit - 0.1:
        wynik = wynik * 10 ** ((sufit - 0.1 - tp) / 20)
    return wynik, sr


def zmierz(sciezka):
    with tempfile.TemporaryDirectory() as tmp:
        wav = sciezka
        if not sciezka.endswith(".wav"):
            wav = str(Path(tmp) / "zdekodowany.wav")
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", sciezka, "-ar", "48000", wav], check=True)
        x, sr = sf.read(wav, dtype="float64", always_2d=True)
    return pyln.Meter(sr).integrated_loudness(x), true_peak(x), int((np.abs(x) >= 0.999).sum())


def main():
    if len(sys.argv) < 4:
        sys.exit("Użycie: dostawa_mowy.py LEKTOR.wav CEL BAZA [wav,mp3,opus]")
    we, opis, baza = sys.argv[1:4]
    formaty = (sys.argv[4] if len(sys.argv) > 4 else "wav").split(",")
    cel, sufit = cel_i_sufit(opis)
    for f in formaty:
        if f != "wav" and f not in KODEKI:
            sys.exit(f"Nieznany format: {f}")
    wynik, sr = master(we, cel, sufit)
    sf.write(f"{baza}.wav", wynik, sr, subtype="PCM_24")
    kod = 0
    for f in formaty:
        if f != "wav":
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{baza}.wav", "-ar", "48000",
                            *KODEKI[f], f"{baza}.{f}"], check=True)
        lufs, tp, obciete = zmierz(f"{baza}.{f}")
        zle = []
        if abs(lufs - cel) > 1:
            zle.append("głośność poza celem ±1 LU")
        if tp > sufit + (TOLERANCJA_STRATNE_DB if f != "wav" else 0):
            zle.append("true peak ponad sufitem")
        if obciete and f == "wav":
            zle.append("są próbki obcięte")
        print(f"{baza}.{f}: {lufs:.1f} LUFS, {tp:.2f} dBTP, obciętych {obciete}, "
              + ("ZGODNY" if not zle else "NIEZGODNY: " + "; ".join(zle)))
        kod = kod or (1 if zle else 0)
    sys.exit(kod)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `scripts/dostawa_mowy.py`
