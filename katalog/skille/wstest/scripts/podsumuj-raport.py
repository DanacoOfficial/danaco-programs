#!/usr/bin/env python3
# skill: wstest
# danaco-id: danaco-id-1283
# program: wstest
# plik: scripts/podsumuj-raport.py
"""Podsumowanie raportu Autobahn (index.json): liczby przypadków według wyniku i lista niezaliczonych."""
import collections
import json
import sys

NIEZALICZONE = {"FAILED"}


def podsumuj(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        raport = json.load(plik)
    niezaliczone_razem = 0
    for agent, przypadki in sorted(raport.items()):
        liczby = collections.Counter(p["behavior"] for p in przypadki.values())
        print(f"{agent}: {len(przypadki)} przypadków")
        for wynik, liczba in sorted(liczby.items()):
            print(f"  {wynik}: {liczba}")
        niezaliczone = sorted((id_ for id_, p in przypadki.items() if p["behavior"] in NIEZALICZONE),
                              key=lambda id_: [int(c) for c in id_.split(".")])
        print("  niezaliczone: " + (", ".join(niezaliczone) if niezaliczone else "brak"))
        niezaliczone_razem += len(niezaliczone)
    return 1 if niezaliczone_razem else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("użycie: podsumuj-raport.py RAPORT/index.json")
    sys.exit(podsumuj(sys.argv[1]))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wstest` · danaco-id-1283 · plik `scripts/podsumuj-raport.py`
