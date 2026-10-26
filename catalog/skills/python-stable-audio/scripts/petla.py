# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/petla.py
"""Pętla bez szwu z nagrania: szuka punktu startu, w którym nagranie jest najbardziej okresowe, i zszywa koniec z początkiem.

Użycie: python-dzwiek petla.py WEJSCIE.wav WYJSCIE.wav (--bpm B --takty N | --dlugosc S) [--przenikanie S] [--metrum 4]
Długość pętli to N taktów przy tempie B (albo S sekund). Wejście musi mieć co najmniej długość pętli plus przenikanie
plus jeden takt zapasu na szukanie punktu startu; zwykle zamawia się o 2-4 s więcej niż pętla.
Metoda: dla każdego startu na siatce 10 ms liczy różnicę między oknem 80 ms kończącym pętlę a oknem kończącym start,
podzieloną przez energię obu okien (im mniejsza, tym lepsza okresowość). Starty, przy których okna lub ciąg dalszy są
cichsze niż 30% mediany poziomu nagrania (wybrzmienie, cisza), są odrzucane, bo ciche okna zawsze wyglądają na zgodne.
Wybiera najlepszy start, a początek pętli zastępuje przenikaniem równej mocy
początku z materiałem, który w nagraniu następuje po końcu pętli. Dzięki temu ostatnia próbka pętli płynnie przechodzi
w pierwszą. Wypisuje skok na szwie przed i po (1 = niewidoczny) oraz wybrany start."""
import argparse
import sys

import numpy as np
import soundfile as sf

KROK_S = 0.01
OKNO_S = 0.08
MIN_POZIOM_WZGLEDNY = 0.3


def skok_na_szwie(x):
    typowy = np.median(np.abs(np.diff(x, axis=0))) + 1e-9
    return float(np.abs(x[-1] - x[0]).max() / typowy)


def najlepszy_start(x, sr, dlugosc, zapas):
    okno = int(OKNO_S * sr)
    maks = len(x) - dlugosc - zapas
    if maks <= okno:
        sys.exit("Nagranie za krótkie na pętlę tej długości: wygeneruj o 2-4 s więcej")
    kroki = len(x) // okno
    rms_okien = np.sqrt((x[: kroki * okno] ** 2).mean(axis=1).reshape(kroki, okno).mean(axis=1))
    prog = MIN_POZIOM_WZGLEDNY * np.median(rms_okien)
    najlepszy, wynik = None, None
    for start in range(okno, maks, int(KROK_S * sr)):
        koniec_petli = x[start + dlugosc - okno:start + dlugosc]
        poczatek = x[start - okno:start]
        dalszy_ciag = x[start + dlugosc:start + dlugosc + zapas]
        energia = np.mean(koniec_petli ** 2) + np.mean(poczatek ** 2)
        if min(np.sqrt(energia / 2), np.sqrt(np.mean(dalszy_ciag ** 2))) < prog:
            continue
        roznica = np.mean((koniec_petli - poczatek) ** 2) / energia
        if wynik is None or roznica < wynik:
            najlepszy, wynik = start, roznica
    if najlepszy is None:
        sys.exit("Brak głośnego fragmentu o okresowym przebiegu: wygeneruj dłuższe nagranie")
    return najlepszy


def zszyj(x, start, dlugosc, przenikanie):
    segment = x[start:start + dlugosc + przenikanie].copy()
    t = np.linspace(0, np.pi / 2, przenikanie)[:, None]
    wchodzi, wychodzi = np.sin(t), np.cos(t)
    petla = segment[:dlugosc].copy()
    petla[:przenikanie] = segment[:przenikanie] * wchodzi + segment[dlugosc:dlugosc + przenikanie] * wychodzi
    return petla


def main():
    parser = argparse.ArgumentParser(description="Pętla bez szwu z nagrania")
    parser.add_argument("wejscie")
    parser.add_argument("wyjscie")
    parser.add_argument("--bpm", type=float)
    parser.add_argument("--takty", type=int)
    parser.add_argument("--metrum", type=int, default=4, help="uderzeń w takcie (domyślnie 4)")
    parser.add_argument("--dlugosc", type=float, help="długość pętli w sekundach zamiast tempa i taktów")
    parser.add_argument("--przenikanie", type=float, default=0.25, help="czas przenikania w sekundach (domyślnie 0,25)")
    args = parser.parse_args()
    if args.dlugosc is None and not (args.bpm and args.takty):
        parser.error("Podaj --bpm i --takty albo --dlugosc")
    x, sr = sf.read(args.wejscie, dtype="float64", always_2d=True)
    sekundy = args.dlugosc if args.dlugosc else args.takty * args.metrum * 60.0 / args.bpm
    dlugosc = int(round(sekundy * sr))
    przenikanie = int(args.przenikanie * sr)
    start = najlepszy_start(x, sr, dlugosc, przenikanie)
    petla = zszyj(x, start, dlugosc, przenikanie)
    przed = skok_na_szwie(x[start:start + dlugosc])
    po = skok_na_szwie(petla)
    sf.write(args.wyjscie, petla, sr, subtype="FLOAT")
    print(f"start {start / sr:.2f} s, długość pętli {dlugosc / sr:.3f} s, skok na szwie przed {przed:.1f}, po {po:.1f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/petla.py`
