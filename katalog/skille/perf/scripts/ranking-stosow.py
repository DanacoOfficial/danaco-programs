#!/usr/bin/env python3
# skill: perf
# danaco-id: danaco-id-0812
# program: perf
# plik: scripts/ranking-stosow.py
# Ranking funkcji z zwiniętych stosów (jeden wiersz: ramki rozdzielone średnikiem, spacja, waga): udział własny i łączny.
# Użycie: ranking-stosow.py PLIK.folded [--ile N] [--filtr TEKST] [--pomin REGEX] [--lacznie]
# Udział własny to czas w samej funkcji (ostatnia ramka stosu); łączny obejmuje także jej wywołania. Sortowanie domyślnie po udziale własnym.
import argparse
import re
from collections import defaultdict


def wczytaj(sciezka):
    wlasne, laczne, suma = defaultdict(int), defaultdict(int), 0
    with open(sciezka, encoding="utf-8", errors="replace") as plik:
        for wiersz in plik:
            wiersz = wiersz.rstrip("\n")
            if " " not in wiersz:
                continue
            stos, waga = wiersz.rsplit(" ", 1)
            if not waga.isdigit():
                continue
            waga = int(waga)
            ramki = stos.split(";")
            suma += waga
            wlasne[ramki[-1]] += waga
            for ramka in set(ramki):
                laczne[ramka] += waga
    return wlasne, laczne, suma


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plik")
    parser.add_argument("--ile", type=int, default=10)
    parser.add_argument("--filtr", default="")
    parser.add_argument("--pomin", default="", help="wyrażenie regularne ramek do pominięcia w rankingu")
    parser.add_argument("--lacznie", action="store_true", help="sortuj po udziale łącznym")
    argumenty = parser.parse_args()
    wlasne, laczne, suma = wczytaj(argumenty.plik)
    if not suma:
        raise SystemExit("brak próbek w pliku")
    zrodlo = laczne if argumenty.lacznie else wlasne
    klucze = sorted(laczne, key=lambda k: zrodlo.get(k, 0), reverse=True)
    print(f"{'własny %':>9}{'łączny %':>10}  funkcja")
    wypisano = 0
    for ramka in klucze:
        if argumenty.filtr and argumenty.filtr not in ramka:
            continue
        if argumenty.pomin and re.search(argumenty.pomin, ramka):
            continue
        print(f"{100 * wlasne.get(ramka, 0) / suma:>9.1f}{100 * laczne[ramka] / suma:>10.1f}  {ramka}")
        wypisano += 1
        if wypisano >= argumenty.ile:
            break


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `perf` · danaco-id-0812 · plik `scripts/ranking-stosow.py`
