# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/podklad-pod-mowe.py
"""Miks podkładu muzycznego z lektorem: miejsce na głos mierzone, nie zgadywane.

Użycie: python-dzwiek podklad-pod-mowe.py PODKLAD.wav LEKTOR.wav MIKS.wav [--odstep 16] [--odslona 6] [--cel -16] [--sr 48000]
Kroki: podkład dostaje wycięcie pasma głosu (-3 dB przy 1,8 kHz) i filtr 60 Hz; poziom podkładu ustawia się tak, by w oknach
z mową jego energia w paśmie 250 Hz-4 kHz leżała --odstep dB (domyślnie 16) poniżej mowy; w pauzach lektora podkład
wraca o --odslona dB (domyślnie 6) z wolnym powrotem 600 ms, a wejście lektora obniża go w 40 ms; po mowie podkład
wybrzmiewa 2 s z wygaszeniem. Miks jest masterowany do --cel LUFS (domyślnie -16) z sufitem true peak -1 dBTP.
Kontrola: odstęp mowa-podkład w oknach z mową po masteringu co najmniej 12 dB, głośność w celu +/-1 LU, true peak do -1 dBTP.
Wypisuje ZGODNY albo NIEZGODNY z powodami, kod 1 przy niezgodności. Podkład krótszy niż lektor z wybrzmieniem kończy
się błędem: zapętl go najpierw skryptem petla.py."""
import argparse
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from pedalboard import Gain, HighpassFilter, Limiter, Pedalboard, PeakFilter
from scipy.signal import butter, resample_poly, sosfilt

OKNO_S = 0.05
WYBRZMIENIE_S = 2.0
PROG_MOWY_DB_PONIZEJ_SZCZYTU = 35.0
MIN_ODSTEP_DB = 12.0
SUFIT_TP_DB = -1.0


def wczytaj(sciezka, sr):
    dane, czestotliwosc = sf.read(sciezka, dtype="float64", always_2d=True)
    if czestotliwosc != sr:
        dane = resample_poly(dane, sr, czestotliwosc, axis=0)
    return dane


def pasmo_mowy(x, sr):
    sos = butter(4, [250, 4000], btype="band", fs=sr, output="sos")
    return sosfilt(sos, x, axis=0)


def rms_okien(x, sr):
    okno = int(OKNO_S * sr)
    liczba = len(x) // okno
    return np.sqrt((x[: liczba * okno].mean(axis=1).reshape(liczba, okno) ** 2).mean(axis=1)) + 1e-9


def okna_z_mowa(mowa, sr):
    rms_db = 20 * np.log10(rms_okien(mowa, sr))
    return rms_db > np.percentile(rms_db, 95) - PROG_MOWY_DB_PONIZEJ_SZCZYTU


def krzywa_wzmocnienia(aktywna, sr, dlugosc, odslona_db):
    """Wzmocnienie podkładu w czasie: 0 dB pod mową, odslona_db w pauzach, atak 40 ms, powrót 600 ms."""
    krok_s = OKNO_S
    cel = np.where(aktywna, 0.0, odslona_db)
    wynik = np.empty(len(cel))
    biezace = cel[0]
    atak = 1 - np.exp(-krok_s / 0.04)
    powrot = 1 - np.exp(-krok_s / 0.6)
    for i, c in enumerate(cel):
        wspolczynnik = atak if c < biezace else powrot
        biezace += (c - biezace) * wspolczynnik
        wynik[i] = biezace
    srodki = (np.arange(len(wynik)) + 0.5) * krok_s * sr
    krzywa_db = np.interp(np.arange(dlugosc), srodki, wynik)
    return 10 ** (krzywa_db / 20)


def true_peak(x):
    return float(20 * np.log10(np.max(np.abs(resample_poly(x, 4, 1, axis=0))) + 1e-12))


def odstep_mowa_podklad(mowa, podklad, sr, aktywna):
    n = min(len(aktywna), len(rms_okien(mowa, sr)), len(rms_okien(podklad, sr)))
    rm = 20 * np.log10(rms_okien(pasmo_mowy(mowa, sr), sr))[:n]
    rp = 20 * np.log10(rms_okien(pasmo_mowy(podklad, sr), sr))[:n]
    return float(np.median((rm - rp)[aktywna[:n]]))


def main():
    parser = argparse.ArgumentParser(description="Miks podkładu z lektorem")
    parser.add_argument("podklad")
    parser.add_argument("lektor")
    parser.add_argument("miks")
    parser.add_argument("--odstep", type=float, default=16.0, help="odstęp mowa-podkład w paśmie głosu, dB")
    parser.add_argument("--odslona", type=float, default=6.0, help="o ile podkład rośnie w pauzach, dB")
    parser.add_argument("--cel", type=float, default=-16.0, help="głośność miksu, LUFS")
    parser.add_argument("--sr", type=int, default=48000)
    args = parser.parse_args()
    sr = args.sr
    lektor = wczytaj(args.lektor, sr)
    podklad = wczytaj(args.podklad, sr)
    dlugosc = len(lektor) + int(WYBRZMIENIE_S * sr)
    if len(podklad) < dlugosc:
        sys.exit(f"Podkład ma {len(podklad) / sr:.1f} s, a potrzeba {dlugosc / sr:.1f} s: zapętl go skryptem petla.py")
    podklad = podklad[:dlugosc]
    lektor = np.vstack([lektor, np.zeros((dlugosc - len(lektor), lektor.shape[1]))])
    if lektor.shape[1] != podklad.shape[1]:
        lektor = np.repeat(lektor.mean(axis=1, keepdims=True), podklad.shape[1], axis=1)
    aktywna = okna_z_mowa(lektor, sr)
    podklad = Pedalboard([HighpassFilter(60), PeakFilter(1800, -3.0, 0.6)])(
        podklad.T.astype(np.float32), sr).T.astype(np.float64)
    rm = np.median(20 * np.log10(rms_okien(pasmo_mowy(lektor, sr), sr))[aktywna[: len(rms_okien(lektor, sr))]])
    rp = np.median(20 * np.log10(rms_okien(pasmo_mowy(podklad, sr), sr))[aktywna[: len(rms_okien(podklad, sr))]])
    podklad = podklad * 10 ** ((rm - args.odstep - rp) / 20)
    podklad = podklad * krzywa_wzmocnienia(aktywna, sr, dlugosc, args.odslona)[:, None]
    n_wygasz = int(WYBRZMIENIE_S * sr)
    podklad[-n_wygasz:] *= np.linspace(1.0, 0.0, n_wygasz)[:, None]
    miks = lektor + podklad
    miernik = pyln.Meter(sr)
    wzmocnienie = args.cel - miernik.integrated_loudness(miks)
    prog = SUFIT_TP_DB - 0.3
    gotowy = miks
    for _ in range(16):
        gotowy = Pedalboard([Gain(wzmocnienie), Limiter(threshold_db=prog, release_ms=100)])(
            miks.T.astype(np.float32), sr).T.astype(np.float64)
        zmierzone = miernik.integrated_loudness(gotowy)
        tp = true_peak(gotowy)
        if tp > SUFIT_TP_DB - 0.1:
            prog -= tp - (SUFIT_TP_DB - 0.1)
        elif abs(zmierzone - args.cel) <= 0.2:
            break
        wzmocnienie += args.cel - zmierzone
    tp = true_peak(gotowy)
    if tp > SUFIT_TP_DB - 0.1:
        poprawka = SUFIT_TP_DB - 0.1 - tp
        gotowy = gotowy * 10 ** (poprawka / 20)
        wzmocnienie += poprawka
        tp = true_peak(gotowy)
    sf.write(args.miks, gotowy, sr, subtype="PCM_24")
    lufs = miernik.integrated_loudness(gotowy)
    odstep = odstep_mowa_podklad(lektor * 10 ** (wzmocnienie / 20), podklad * 10 ** (wzmocnienie / 20), sr, aktywna)
    print(f"miks {lufs:.1f} LUFS, true peak {tp:.2f} dBTP, odstęp mowa-podkład {odstep:.1f} dB, zapis {args.miks}")
    zle = []
    if odstep < MIN_ODSTEP_DB:
        zle.append(f"odstęp mowa-podkład poniżej {MIN_ODSTEP_DB:.0f} dB")
    if abs(lufs - args.cel) > 1:
        zle.append("głośność poza celem ±1 LU")
    if tp > SUFIT_TP_DB:
        zle.append("true peak ponad sufitem")
    print("ZGODNY" if not zle else "NIEZGODNY: " + "; ".join(zle))
    sys.exit(1 if zle else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/podklad-pod-mowe.py`
