#!/usr/bin/env python3
# skill: biosnoop-bpfcc
# danaco-id: danaco-id-1235
# program: biosnoop-bpfcc
# plik: scripts/podsumuj-procesy.py
"""Ranking procesów z wyniku biosnoop: liczba operacji, bajty i najdłuższa operacja (malejąco po bajtach).

Użycie: podsumuj-procesy.py PLIK [--ile N]
"""
import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--ile", type=int, default=20, help="liczba procesów w rankingu")
    args = parser.parse_args()
    naglowek = None
    procesy = {}
    with open(args.plik, encoding="utf-8", errors="replace") as plik:
        for linia in plik:
            pola = linia.split()
            if not pola:
                continue
            if pola[0].startswith("TIME"):
                naglowek = pola
                continue
            if naglowek is None or len(pola) < len(naglowek):
                continue
            # Nazwa procesu może zawierać spacje, więc pola liczone są od końca wiersza.
            ogon = len(naglowek) - 3
            koniec = pola[-ogon:]
            pid = pola[-ogon - 1]
            nazwa = " ".join(pola[1:-ogon - 1])
            bajty = int(koniec[naglowek.index("BYTES") - 3])
            opoznienie = float(koniec[-1])
            wpis = procesy.setdefault((nazwa, pid), [0, 0, 0.0])
            wpis[0] += 1
            wpis[1] += bajty
            wpis[2] = max(wpis[2], opoznienie)
    if not procesy:
        print("brak operacji w wyniku", file=sys.stderr)
        sys.exit(1)
    ranking = sorted(procesy.items(), key=lambda x: x[1][1], reverse=True)[: args.ile]
    for (nazwa, pid), (liczba, bajty, najdluzsza) in ranking:
        print(f"{nazwa} ({pid}): operacji {liczba}, bajtów {bajty}, najdłuższa {najdluzsza:.3f} ms")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `biosnoop-bpfcc` · danaco-id-1235 · plik `scripts/podsumuj-procesy.py`
