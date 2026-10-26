#!/usr/bin/env python3
# skill: runqlat-bpfcc
# danaco-id: danaco-id-1238
# program: runqlat-bpfcc
# plik: scripts/podsumuj-kolejke.py
"""Podsumowuje histogram runqlat: liczba wybudzeń, odsetek od progu i przedział 99. percentyla.

Użycie: podsumuj-kolejke.py [--prog-ms N] PLIK
Histogram mikrosekundowy jest przeliczany na milisekundy; osobne histogramy (-P, -L) liczone są osobno.
"""
import argparse
import re
import sys

WIERSZ = re.compile(r"^\s*(\d+)\s*->\s*(\d+)\s*:\s*(\d+)")


def histogramy(sciezka):
    nazwa, jednostka, wynik = "wszystkie", 1.0, {}
    with open(sciezka, encoding="utf-8", errors="replace") as plik:
        for linia in plik:
            tekst = linia.strip()
            if tekst.startswith(("pid =", "tid =", "pidns =")):
                nazwa = tekst
            elif "usecs" in tekst:
                jednostka = 0.001
            elif "msecs" in tekst:
                jednostka = 1.0
            else:
                dopasowanie = WIERSZ.match(linia)
                if dopasowanie:
                    dol, gora, liczba = (int(x) for x in dopasowanie.groups())
                    wynik.setdefault(nazwa, []).append((dol * jednostka, gora * jednostka, liczba))
    return wynik


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--prog-ms", type=float, default=4.0, help="próg w milisekundach (domyślnie 4)")
    args = parser.parse_args()
    dane = histogramy(args.plik)
    if not dane:
        print("brak histogramu na wejściu", file=sys.stderr)
        sys.exit(1)
    for nazwa, wiersze in dane.items():
        razem = sum(w[2] for w in wiersze)
        if not razem:
            continue
        powyzej = sum(w[2] for w in wiersze if w[0] >= args.prog_ms)
        narastajaco, p99 = 0, wiersze[-1]
        for wiersz in wiersze:
            narastajaco += wiersz[2]
            if narastajaco >= 0.99 * razem:
                p99 = wiersz
                break
        print(f"{nazwa}: {razem} wybudzeń, od {args.prog_ms:g} ms: {powyzej} ({100.0 * powyzej / razem:.2f}%), "
              f"99. percentyl w przedziale {p99[0]:g} -> {p99[1]:g} ms")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `runqlat-bpfcc` · danaco-id-1238 · plik `scripts/podsumuj-kolejke.py`
