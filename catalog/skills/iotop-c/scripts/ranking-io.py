#!/usr/bin/env python3
# skill: iotop-c
# danaco-id: danaco-id-1254
# program: iotop-c
# plik: scripts/ranking-io.py
"""Ranking procesów z wyniku 'iotop-c -b -o -P -k -n N': suma odczytu i zapisu (KB/s) ze wszystkich iteracji.

Działa z przecinkiem i kropką dziesiętną (lokalizacja pl_PL albo C).
Użycie: sudo iotop-c -b -o -P -k -n 5 | ranking-io.py [--ile N]   albo   ranking-io.py PLIK
"""
import argparse
import re
import sys

WIERSZ = re.compile(r"^\s*(\d+)\s+(\S+)\s+(\S+)\s+([\d.,]+) K/s\s+([\d.,]+) K/s\s+\S+ %\s+\S+ %\s+(.*)$")


def liczba(tekst):
    return float(tekst.replace(",", "."))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik", nargs="?", default="-")
    parser.add_argument("--ile", type=int, default=10)
    args = parser.parse_args()
    zrodlo = sys.stdin if args.plik == "-" else open(args.plik, encoding="utf-8", errors="replace")
    iteracje, procesy = 0, {}
    for linia in zrodlo:
        if linia.lstrip().startswith("Total DISK READ"):
            iteracje += 1
            continue
        dopasowanie = WIERSZ.match(linia)
        if dopasowanie:
            pid, _prio, konto, odczyt, zapis, polecenie = dopasowanie.groups()
            wpis = procesy.setdefault((polecenie.strip(), pid, konto), [0.0, 0.0])
            wpis[0] += liczba(odczyt)
            wpis[1] += liczba(zapis)
    if not procesy:
        print(f"iteracji: {iteracje}, brak procesów z I/O (uruchom z -o -P -k przez sudo)")
        return
    print(f"iteracji: {iteracje}; średnio KB/s w czasie pomiaru")
    dzielnik = max(iteracje, 1)
    for (polecenie, pid, konto), (odczyt, zapis) in sorted(procesy.items(), key=lambda x: sum(x[1]), reverse=True)[: args.ile]:
        print(f"{polecenie} ({pid}, {konto}): odczyt {odczyt / dzielnik:.1f}, zapis {zapis / dzielnik:.1f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `iotop-c` · danaco-id-1254 · plik `scripts/ranking-io.py`
