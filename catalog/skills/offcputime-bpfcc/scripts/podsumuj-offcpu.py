#!/usr/bin/env python3
# skill: offcputime-bpfcc
# danaco-id: danaco-id-1239
# program: offcputime-bpfcc
# plik: scripts/podsumuj-offcpu.py
"""Przetwarza wynik offcputime: suma czasu poza procesorem na proces albo stosy zwinięte (--zwin).

Użycie: podsumuj-offcpu.py [--zwin] [--ile N] PLIK
Format zwinięty: 'proces;ramka_zewnętrzna;...;ramka_najgłębsza mikrosekundy' dla flamegraph.
"""
import argparse
import re
import sys

PROCES = re.compile(r"^\s*-\s+(.*?)\s*\((\d+)\)\s*$")


def bloki(sciezka):
    ramki = []
    proces = None
    with open(sciezka, encoding="utf-8", errors="replace") as plik:
        for linia in plik:
            tekst = linia.strip()
            if not tekst or tekst.startswith("Tracing"):
                ramki, proces = [], None
                continue
            dopasowanie = PROCES.match(linia)
            if dopasowanie:
                proces = (dopasowanie.group(1).strip(), dopasowanie.group(2))
            elif proces and tekst.isdigit():
                yield proces, ramki, int(tekst)
                ramki, proces = [], None
            else:
                ramki.append(tekst)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--zwin", action="store_true", help="wypisz stosy w formacie zwiniętym")
    parser.add_argument("--ile", type=int, default=20, help="liczba procesów w podsumowaniu")
    args = parser.parse_args()
    sumy = {}
    zwiniete = {}
    for (nazwa, pid), ramki, czas in bloki(args.plik):
        sumy[(nazwa, pid)] = sumy.get((nazwa, pid), 0) + czas
        klucz = ";".join([nazwa] + list(reversed(ramki)))
        zwiniete[klucz] = zwiniete.get(klucz, 0) + czas
    if not sumy:
        print("brak bloków stosu na wejściu", file=sys.stderr)
        sys.exit(1)
    if args.zwin:
        for klucz, czas in sorted(zwiniete.items(), key=lambda x: x[1], reverse=True):
            print(f"{klucz} {czas}")
        return
    print(f"razem: {len(sumy)} procesów, {sum(sumy.values()) / 1000:.1f} ms poza procesorem")
    for (nazwa, pid), czas in sorted(sumy.items(), key=lambda x: x[1], reverse=True)[: args.ile]:
        print(f"{nazwa} ({pid}): {czas / 1000:.1f} ms")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `offcputime-bpfcc` · danaco-id-1239 · plik `scripts/podsumuj-offcpu.py`
