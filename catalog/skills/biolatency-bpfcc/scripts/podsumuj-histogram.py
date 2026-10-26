#!/usr/bin/env python3
# skill: biolatency-bpfcc
# danaco-id: danaco-id-1234
# program: biolatency-bpfcc
# plik: scripts/podsumuj-histogram.py
"""Podsumowuje histogram biolatency: liczba operacji i odsetek powyżej progu dla każdego dysku.

Użycie: podsumuj-histogram.py [--prog-ms N] PLIK [PLIK...]
Próg dotyczy dolnej granicy przedziału; histogram mikrosekundowy jest przeliczany na milisekundy.
"""
import argparse
import re
import sys

WIERSZ = re.compile(r"^\s*(\d+)\s*->\s*(\d+)\s*:\s*(\d+)")


def czytaj(sciezka):
    wyniki = {}
    dysk, jednostka = "wszystkie", 1.0
    with open(sciezka, encoding="utf-8", errors="replace") as plik:
        for linia in plik:
            if linia.strip().startswith("disk ="):
                dysk = linia.split("=", 1)[1].strip()
            elif "usecs" in linia:
                jednostka = 0.001
            elif "msecs" in linia:
                jednostka = 1.0
            else:
                dopasowanie = WIERSZ.match(linia)
                if dopasowanie:
                    dol, _, liczba = (int(x) for x in dopasowanie.groups())
                    wyniki.setdefault(dysk, []).append((dol * jednostka, liczba))
    return wyniki


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--prog-ms", type=float, default=10.0, help="próg w milisekundach (domyślnie 10)")
    parser.add_argument("pliki", nargs="+")
    args = parser.parse_args()
    znaleziono = False
    for sciezka in args.pliki:
        for dysk, wiersze in czytaj(sciezka).items():
            znaleziono = True
            razem = sum(liczba for _, liczba in wiersze)
            wolne = sum(liczba for dol, liczba in wiersze if dol >= args.prog_ms)
            odsetek = 100.0 * wolne / razem if razem else 0.0
            prog = f"{args.prog_ms:g}"
            print(f"{dysk}: {razem} operacji, powyżej {prog} ms: {wolne} ({odsetek:.2f}%)")
    if not znaleziono:
        print("brak histogramu na wejściu", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `biolatency-bpfcc` · danaco-id-1234 · plik `scripts/podsumuj-histogram.py`
