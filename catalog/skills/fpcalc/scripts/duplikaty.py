#!/usr/bin/env python3
# skill: fpcalc
# danaco-id: danaco-id-0499
# program: fpcalc
# plik: scripts/duplikaty.py
"""Pary nagrań o podobnym odcisku w katalogu (także przekodowane i przycięte kopie).

Użycie: duplikaty.py KATALOG [prog] [maks_przesuniecie]
Wypisuje wiersze "zgodność<TAB>plik A<TAB>plik B" dla par powyżej progu (domyślnie 0,85).
Pliki bez odcisku (za krótkie, uszkodzone) trafiają na stderr jako POMINIETY.
Koszt porównań rośnie kwadratowo z liczbą plików; przy setkach plików zmniejsz maks_przesuniecie.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROZSZERZENIA = (".mp3", ".flac", ".ogg", ".opus", ".m4a", ".wav", ".mp4", ".mkv")


def odcisk(sciezka):
    wynik = subprocess.run(["fpcalc", "-raw", "-json", sciezka], capture_output=True, text=True)
    if wynik.returncode != 0:
        return sciezka, None
    return sciezka, json.loads(wynik.stdout)["fingerprint"]


def zgodnosc(a, b, maks):
    najlepsza = 0.0
    for przes in range(-maks, maks + 1):
        pary = [(a[i], b[i + przes]) for i in range(len(a)) if 0 <= i + przes < len(b)]
        if len(pary) >= 50:
            rozne = sum(bin(x ^ y).count("1") for x, y in pary)
            najlepsza = max(najlepsza, 1 - rozne / (32 * len(pary)))
    return najlepsza


def main():
    if len(sys.argv) < 2:
        sys.exit("Użycie: duplikaty.py KATALOG [prog] [maks_przesuniecie]")
    katalog = sys.argv[1]
    prog = float(sys.argv[2]) if len(sys.argv) > 2 else 0.85
    maks = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    pliki = sorted(os.path.join(r, f) for r, _, nazwy in os.walk(katalog)
                   for f in nazwy if f.lower().endswith(ROZSZERZENIA))
    with ThreadPoolExecutor(4) as pula:
        odciski = list(pula.map(odcisk, pliki))
    dobre = []
    for sciezka, wartosci in odciski:
        if wartosci is None:
            print(f"POMINIETY (brak odcisku): {sciezka}", file=sys.stderr)
        else:
            dobre.append((sciezka, wartosci))
    for i in range(len(dobre)):
        for j in range(i + 1, len(dobre)):
            wartosc = zgodnosc(dobre[i][1], dobre[j][1], maks)
            if wartosc >= prog:
                print(f"{wartosc:.3f}\t{dobre[i][0]}\t{dobre[j][0]}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fpcalc` · danaco-id-0499 · plik `scripts/duplikaty.py`
