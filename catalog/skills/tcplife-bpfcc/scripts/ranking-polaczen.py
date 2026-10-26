#!/usr/bin/env python3
# skill: tcplife-bpfcc
# danaco-id: danaco-id-1236
# program: tcplife-bpfcc
# plik: scripts/ranking-polaczen.py
"""Ranking procesów i adresów zdalnych z wyniku tcplife: liczba połączeń i kilobajty w obie strony.

Użycie: ranking-polaczen.py PLIK [--ile N]
Kolumny są czytane od końca wiersza, więc nazwa procesu może zawierać spacje.
"""
import argparse
import sys


def dodaj(slownik, klucz, wyslane, odebrane):
    wpis = slownik.setdefault(klucz, [0, 0.0, 0.0])
    wpis[0] += 1
    wpis[1] += wyslane
    wpis[2] += odebrane


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--ile", type=int, default=10)
    args = parser.parse_args()
    procesy, zdalne = {}, {}
    with open(args.plik, encoding="utf-8", errors="replace") as plik:
        for linia in plik:
            pola = linia.split()
            if len(pola) < 9 or not pola[-1].replace(".", "", 1).isdigit():
                continue
            rport, raddr = pola[-4], pola[-5]
            wyslane, odebrane = float(pola[-3]), float(pola[-2])
            poczatek = 2 if ":" in pola[0] else 1
            nazwa = " ".join(pola[poczatek:-7])
            dodaj(procesy, nazwa, wyslane, odebrane)
            dodaj(zdalne, f"{raddr}:{rport}", wyslane, odebrane)
    if not procesy:
        print("brak połączeń w wyniku", file=sys.stderr)
        sys.exit(1)
    for tytul, dane in (("procesy", procesy), ("adresy zdalne", zdalne)):
        print(f"{tytul}:")
        for klucz, (liczba, wyslane, odebrane) in sorted(dane.items(), key=lambda x: x[1][1] + x[1][2],
                                                         reverse=True)[: args.ile]:
            print(f"  {klucz}: połączeń {liczba}, wysłane {wyslane:.1f} KB, odebrane {odebrane:.1f} KB")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tcplife-bpfcc` · danaco-id-1236 · plik `scripts/ranking-polaczen.py`
