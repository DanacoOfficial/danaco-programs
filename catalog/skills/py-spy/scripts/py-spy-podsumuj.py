#!/usr/bin/env python3
# skill: py-spy
# danaco-id: danaco-id-0825
# program: py-spy
# plik: scripts/py-spy-podsumuj.py
"""Tabela SELF/TOTAL z pliku py-spy record -f raw (format collapsed: ramki;ramki liczba).

Użycie: py-spy-podsumuj.py profil.txt [--n 10] [--filtr tekst]
SELF = próbki, w których ramka była ostatnia (czas własny), TOTAL = próbki, w których wystąpiła.
"""
import argparse
import collections
import sys


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        for wiersz in f:
            wiersz = wiersz.rstrip("\n")
            if not wiersz:
                continue
            stos, _, liczba = wiersz.rpartition(" ")
            yield stos.split(";"), int(liczba)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--n", type=int, default=10, help="liczba wierszy tabeli")
    parser.add_argument("--filtr", default="", help="pokaż tylko ramki zawierające ten tekst")
    args = parser.parse_args()

    wlasny = collections.Counter()
    calkowity = collections.Counter()
    suma = 0
    for ramki, liczba in wczytaj(args.plik):
        ramki = [r for r in ramki if not r.startswith(("process ", "thread "))]
        if not ramki:
            continue
        suma += liczba
        wlasny[ramki[-1]] += liczba
        for ramka in set(ramki):
            calkowity[ramka] += liczba
    if suma == 0:
        sys.exit("brak próbek w pliku — program zakończył się przed pierwszą próbką albo wszystkie były bezczynne")

    print(f"próbek: {suma}")
    print(f"{'SELF%':>6} {'TOTAL%':>7}  ramka")
    ranking = sorted(calkowity, key=lambda r: (wlasny[r], calkowity[r]), reverse=True)
    pokazane = 0
    for ramka in ranking:
        if args.filtr not in ramka:
            continue
        print(f"{100 * wlasny[ramka] / suma:6.1f} {100 * calkowity[ramka] / suma:7.1f}  {ramka}")
        pokazane += 1
        if pokazane >= args.n:
            break


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `py-spy` · danaco-id-0825 · plik `scripts/py-spy-podsumuj.py`
