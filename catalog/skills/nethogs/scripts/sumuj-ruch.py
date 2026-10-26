#!/usr/bin/env python3
# skill: nethogs
# danaco-id: danaco-id-1255
# program: nethogs
# plik: scripts/sumuj-ruch.py
"""Sumuje wynik trybu śledzenia 'nethogs -t' (program/PID/UID, wysłane, odebrane) z wielu odświeżeń.

Podaje średnią prędkość (KB/s przy -v 0) na program z wszystkich bloków 'Refreshing:'.
Użycie: sudo nethogs -t -b -c 5 -d 2 enp6s0 | sumuj-ruch.py [--ile N]   albo   sumuj-ruch.py PLIK
"""
import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik", nargs="?", default="-")
    parser.add_argument("--ile", type=int, default=10)
    args = parser.parse_args()
    zrodlo = sys.stdin if args.plik == "-" else open(args.plik, encoding="utf-8", errors="replace")
    odswiezenia, ruch = 0, {}
    for linia in zrodlo:
        if linia.startswith("Refreshing:"):
            odswiezenia += 1
            continue
        pola = linia.rstrip("\n").split("\t")
        if odswiezenia == 0 or len(pola) != 3:
            continue
        sciezka = pola[0].rsplit("/", 2)
        program = sciezka[0] if len(sciezka) == 3 else pola[0]
        try:
            wyslane, odebrane = float(pola[1]), float(pola[2])
        except ValueError:
            continue
        wpis = ruch.setdefault(program, [0.0, 0.0])
        wpis[0] += wyslane
        wpis[1] += odebrane
    if not ruch:
        print(f"odświeżeń: {odswiezenia}, brak ruchu w wyniku")
        return
    print(f"odświeżeń: {odswiezenia}; średnio na odświeżenie (jednostka jak w -v)")
    for program, (wyslane, odebrane) in sorted(ruch.items(), key=lambda x: sum(x[1]), reverse=True)[: args.ile]:
        print(f"{program}: wysłane {wyslane / odswiezenia:.2f}, odebrane {odebrane / odswiezenia:.2f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nethogs` · danaco-id-1255 · plik `scripts/sumuj-ruch.py`
