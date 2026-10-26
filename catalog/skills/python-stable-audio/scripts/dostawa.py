# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/dostawa.py
"""Mastering muzyki i efektów do celu dostawy z kontrolą wyniku.

Użycie: python-dzwiek dostawa.py WEJSCIE.wav CEL [WYJSCIE.wav] [--sr 48000]
CEL:
  siec     -14 LUFS, sufit -1 dBTP: muzyka do serwisów i aplikacji
  podklad  -16 LUFS, sufit -1 dBTP: podkład pod mowę; wycina pasmo głosu (-3 dB przy 1,8 kHz) i 60 Hz poniżej
  film     -23 LUFS, sufit -1 dBTP: materiał do filmu z własnym miksem
  dzingiel -14 LUFS, sufit -1 dBTP: skraca ciszę na początku do 20 ms, wygasza koniec 30 ms, sprawdza zakończenie
  efekt-ui szczyt -3 dBFS, sufit -1 dBTP: przycina ciszę, wejście 2 ms, wyjście 15 ms, usuwa składową stałą, sprawdza trzaski
  LUFS,SUFIT (np. -16,-1) własny cel głośności.
Łańcuch dla celów głośnościowych: filtr 30 Hz, wzmocnienie, limiter, korekta po pomiarze (limiter podnosi poziom, więc
poziom końcowy ustala dopiero pomiar po nim). Zapis 24 bit. Kod 1, gdy cel lub kontrola nie zostały dotrzymane."""
import argparse
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from pedalboard import Gain, HighpassFilter, Limiter, Pedalboard, PeakFilter
from scipy.signal import resample_poly

CELE = {
    "siec": (-14.0, -1.0),
    "podklad": (-16.0, -1.0),
    "film": (-23.0, -1.0),
    "dzingiel": (-14.0, -1.0),
}
SZCZYT_EFEKTU_DB = -3.0
SUFIT_EFEKTU_DB = -1.0
TOLERANCJA_LU = 0.2
MAKS_ITERACJI = 16
PROG_CISZY_DB = -50.0
MAKS_BRZEG_PROBKI = 0.002
MAKS_DC = 0.002
MAKS_DLUGOSC_EFEKTU_S = 2.0
MAKS_CISZA_KONCA_DZINGLA_S = 0.3


def true_peak(x):
    return float(20 * np.log10(np.max(np.abs(resample_poly(x, 4, 1, axis=1))) + 1e-12))


def przytnij_cisze(x, sr, zostaw_przed_s, zostaw_po_s):
    obwiednia = 20 * np.log10(np.abs(x).max(axis=1) + 1e-9)
    glosne = np.where(obwiednia > PROG_CISZY_DB)[0]
    if not len(glosne):
        return x
    poczatek = max(0, glosne[0] - int(zostaw_przed_s * sr))
    koniec = min(len(x), glosne[-1] + 1 + int(zostaw_po_s * sr))
    return x[poczatek:koniec]


def wygas(x, sr, wejscie_ms, wyjscie_ms):
    x = x.copy()
    n_we = min(len(x), int(wejscie_ms * sr / 1000))
    n_wy = min(len(x), int(wyjscie_ms * sr / 1000))
    if n_we:
        x[:n_we] *= np.linspace(0.0, 1.0, n_we)[:, None]
    if n_wy:
        x[-n_wy:] *= np.linspace(1.0, 0.0, n_wy)[:, None]
    return x


def cisza_konca(x, sr):
    obwiednia = 20 * np.log10(np.abs(x).max(axis=1) + 1e-9)
    glosne = np.where(obwiednia > PROG_CISZY_DB)[0]
    return (len(x) - 1 - glosne[-1]) / sr if len(glosne) else len(x) / sr


def mastering_glosnosci(dane, sr, cel, sufit, wycinanie_mowy):
    miernik = pyln.Meter(sr)
    przed = miernik.integrated_loudness(dane)
    wzmocnienie = cel - przed
    prog = sufit - 0.3
    wynik = dane
    filtry = [HighpassFilter(60 if wycinanie_mowy else 30)]
    if wycinanie_mowy:
        filtry.append(PeakFilter(1800, -3.0, 0.6))
    for _ in range(MAKS_ITERACJI):
        lancuch = Pedalboard(filtry + [Gain(wzmocnienie), Limiter(threshold_db=prog, release_ms=100)])
        wynik = lancuch(dane.T.astype(np.float32), sr).T.astype(np.float64)
        zmierzone = miernik.integrated_loudness(wynik)
        tp = true_peak(wynik.T)
        if tp > sufit - 0.1:
            prog -= tp - (sufit - 0.1)
        elif abs(zmierzone - cel) <= TOLERANCJA_LU:
            break
        wzmocnienie += cel - zmierzone
    return wynik, przed


def parametry_celu(opis):
    if opis in CELE:
        return CELE[opis]
    if "," in opis:
        lufs, sufit = opis.split(",")
        return float(lufs), float(sufit)
    sys.exit(f"Nieznany cel: {opis}")


def main():
    parser = argparse.ArgumentParser(description="Mastering do celu dostawy")
    parser.add_argument("wejscie")
    parser.add_argument("cel")
    parser.add_argument("wyjscie", nargs="?")
    parser.add_argument("--sr", type=int, help="częstotliwość wyniku, np. 48000 do wideo")
    args = parser.parse_args()
    wy = args.wyjscie or args.wejscie.rsplit(".", 1)[0] + "-master.wav"
    dane, sr = sf.read(args.wejscie, dtype="float64", always_2d=True)
    if args.sr and args.sr != sr:
        dane = resample_poly(dane, args.sr, sr, axis=0)
        sr = args.sr
    miernik = pyln.Meter(sr)
    zle = []
    if args.cel == "efekt-ui":
        dane = dane - dane.mean(axis=0)
        dane = przytnij_cisze(dane, sr, 0.005, 0.05)
        dane = wygas(dane, sr, 2, 15)
        wzmocnienie = SZCZYT_EFEKTU_DB - 20 * np.log10(np.abs(dane).max() + 1e-12)
        wynik = dane * 10 ** (wzmocnienie / 20)
        przed = miernik.integrated_loudness(dane) if len(dane) >= int(0.4 * sr) else float("nan")
        cel, sufit = SZCZYT_EFEKTU_DB, SUFIT_EFEKTU_DB
        if len(wynik) / sr > MAKS_DLUGOSC_EFEKTU_S:
            zle.append(f"efekt dłuższy niż {MAKS_DLUGOSC_EFEKTU_S:.0f} s")
        if np.abs(wynik[[0, -1]]).max() > MAKS_BRZEG_PROBKI:
            zle.append("trzask na brzegu pliku")
    else:
        cel, sufit = parametry_celu(args.cel)
        if args.cel == "dzingiel":
            dane = przytnij_cisze(dane, sr, 0.02, 0.05)
            dane = wygas(dane, sr, 0, 30)
        wynik, przed = mastering_glosnosci(dane, sr, cel, sufit, args.cel == "podklad")
    tp = true_peak(wynik.T)
    if tp > sufit:
        wynik = wynik * 10 ** ((sufit - 0.1 - tp) / 20)
        tp = true_peak(wynik.T)
    sf.write(wy, wynik, sr, subtype="PCM_24")
    obciete = int((np.abs(wynik) >= 0.999).sum())
    lufs = miernik.integrated_loudness(wynik) if len(wynik) >= int(0.4 * sr) else float("nan")
    if args.cel != "efekt-ui" and abs(lufs - cel) > 1:
        zle.append("głośność poza celem ±1 LU")
    if args.cel == "dzingiel" and cisza_konca(wynik, sr) > MAKS_CISZA_KONCA_DZINGLA_S:
        zle.append("cisza na końcu dżingla")
    szczyt = 20 * np.log10(np.abs(wynik).max() + 1e-12)
    print(f"przed {przed:.1f} LUFS, po {lufs:.1f} LUFS, szczyt {szczyt:.2f} dBFS, true peak {tp:.2f} dBTP, "
          f"obciete {obciete}, długość {len(wynik) / sr:.2f} s, zapis {wy}")
    if tp > sufit:
        zle.append("true peak ponad sufitem")
    if obciete:
        zle.append("są próbki obcięte")
    if abs(wynik.mean()) > MAKS_DC:
        zle.append("składowa stała")
    print("ZGODNY" if not zle else "NIEZGODNY: " + "; ".join(zle))
    sys.exit(1 if zle else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/dostawa.py`
