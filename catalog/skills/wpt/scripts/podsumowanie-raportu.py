#!/usr/bin/env python3
# skill: wpt
# danaco-id: danaco-id-1265
# program: wpt
# plik: scripts/podsumowanie-raportu.py
"""Zlicza wyniki raportu wptreport po katalogach testów; z drugim raportem pokazuje testy, które zmieniły wynik."""
import argparse
import collections
import json


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return json.load(plik)["results"]


def zaliczone(wynik):
    podtesty = wynik["subtests"]
    if podtesty:
        return sum(1 for p in podtesty if p["status"] == "PASS"), len(podtesty)
    return (1 if wynik["status"] in ("PASS", "OK") else 0), 1


def katalog(test, glebokosc):
    czesci = test.strip("/").split("/")
    return "/".join(czesci[:glebokosc])


def podsumuj(wyniki, glebokosc):
    suma = collections.defaultdict(lambda: [0, 0])
    for wynik in wyniki:
        z, w = zaliczone(wynik)
        wpis = suma[katalog(wynik["test"], glebokosc)]
        wpis[0] += z
        wpis[1] += w
    return suma


def porownaj(przed, po):
    stare = {w["test"]: zaliczone(w) for w in przed}
    zmiany = []
    for wynik in po:
        z, w = zaliczone(wynik)
        if wynik["test"] in stare and stare[wynik["test"]][0] != z:
            zmiany.append((wynik["test"], stare[wynik["test"]][0], z, w))
    return zmiany


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raport")
    parser.add_argument("--po", help="drugi raport do porównania (regresje i poprawy)")
    parser.add_argument("--glebokosc", type=int, default=2, help="ile członów ścieżki grupuje katalog")
    argumenty = parser.parse_args()
    wyniki = wczytaj(argumenty.raport)
    for nazwa, (z, w) in sorted(podsumuj(wyniki, argumenty.glebokosc).items()):
        print(f"{nazwa}\t{z}/{w}\t{100 * z / w:.1f}%")
    if argumenty.po:
        for test, bylo, jest, w in porownaj(wyniki, wczytaj(argumenty.po)):
            print(f"{'REGRESJA' if jest < bylo else 'POPRAWA'}\t{test}\t{bylo}->{jest}/{w}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wpt` · danaco-id-1265 · plik `scripts/podsumowanie-raportu.py`
