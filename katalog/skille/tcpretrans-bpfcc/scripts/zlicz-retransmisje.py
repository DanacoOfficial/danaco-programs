#!/usr/bin/env python3
# skill: tcpretrans-bpfcc
# danaco-id: danaco-id-1237
# program: tcpretrans-bpfcc
# plik: scripts/zlicz-retransmisje.py
"""Zlicza retransmisje z wyniku tcpretrans-bpfcc: na połączenie (ze stanem) i na host zdalny.

Użycie: zlicz-retransmisje.py PLIK [--ile N]
"""
import argparse
import re
import sys

WIERSZ = re.compile(r"^\d\d:\d\d:\d\d\s+\d+\s+(\S+)\s+(\S+)\s+(\S+)\s*$")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--ile", type=int, default=15)
    args = parser.parse_args()
    polaczenia, hosty = {}, {}
    with open(args.plik, encoding="utf-8", errors="replace") as plik:
        for linia in plik:
            dopasowanie = WIERSZ.match(linia.strip())
            if not dopasowanie:
                continue
            lokalny, zdalny, stan = dopasowanie.groups()
            klucz = f"{lokalny} -> {zdalny}  {stan}"
            polaczenia[klucz] = polaczenia.get(klucz, 0) + 1
            host = zdalny.rsplit(":", 1)[0]
            hosty[host] = hosty.get(host, 0) + 1
    if not polaczenia:
        print("brak retransmisji w wyniku")
        sys.exit(0)
    for klucz, liczba in sorted(polaczenia.items(), key=lambda x: x[1], reverse=True)[: args.ile]:
        print(f"{liczba}  {klucz}")
    print("hosty zdalne: " + ", ".join(f"{h} {n}" for h, n in sorted(hosty.items(), key=lambda x: x[1], reverse=True)[: args.ile]))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tcpretrans-bpfcc` · danaco-id-1237 · plik `scripts/zlicz-retransmisje.py`
