#!/usr/bin/env python3
# skill: fpcalc
# danaco-id: danaco-id-0499
# program: fpcalc
# plik: scripts/porownaj.py
"""Podobieństwo dwóch nagrań z surowych odcisków fpcalc.

Użycie: porownaj.py A B [maks_przesuniecie] [dlugosc_analizy]
Wypisuje zgodność bitową (1,0 identyczne, ok. 0,5 przypadek) i przesunięcie najlepszego
dopasowania w wartościach odcisku (1 wartość to ok. 0,124 s). Kod 2, gdy fpcalc nie dał odcisku.
"""
import json
import subprocess
import sys


def odcisk(sciezka, dlugosc):
    wynik = subprocess.run(["fpcalc", "-raw", "-json", "-length", str(dlugosc), sciezka],
                           capture_output=True, text=True)
    if wynik.returncode != 0:
        sys.exit(f"brak odcisku: {sciezka}: {wynik.stderr.strip()}")
    return json.loads(wynik.stdout)["fingerprint"]


def zgodnosc(a, b, maks):
    najlepsza = (0.0, 0)
    for przes in range(-maks, maks + 1):
        pary = [(a[i], b[i + przes]) for i in range(len(a)) if 0 <= i + przes < len(b)]
        if len(pary) < 20:
            continue
        rozne = sum(bin(x ^ y).count("1") for x, y in pary)
        wartosc = 1 - rozne / (32 * len(pary))
        if wartosc > najlepsza[0]:
            najlepsza = (wartosc, przes)
    return najlepsza


def main():
    if len(sys.argv) < 3:
        sys.exit("Użycie: porownaj.py A B [maks_przesuniecie] [dlugosc_analizy]")
    maks = int(sys.argv[3]) if len(sys.argv) > 3 else 80
    dlugosc = int(sys.argv[4]) if len(sys.argv) > 4 else 120
    wartosc, przes = zgodnosc(odcisk(sys.argv[1], dlugosc), odcisk(sys.argv[2], dlugosc), maks)
    print(f"zgodnosc={wartosc:.3f} przesuniecie={przes}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fpcalc` · danaco-id-0499 · plik `scripts/porownaj.py`
