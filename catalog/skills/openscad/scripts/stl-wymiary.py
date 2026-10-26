#!/usr/bin/env python3
# skill: openscad · danaco-id: danaco-id-0024 · program: openscad · plik: scripts/stl-wymiary.py
# skill: openscad
# program: openscad
# plik: scripts/stl-wymiary.py
"""Odczytuje binarny albo tekstowy STL i wypisuje JSON z kontrolą bryły.

Wynik: liczba trójkątów, wymiary obwiedni, objętość w mm3 (twierdzenie o dywergencji),
pole powierzchni i znacznik szczelności (każda krawędź współdzielona przez dokładnie
dwa trójkąty). Skrypt nie wymaga bibliotek poza standardową.

Użycie: stl-wymiary.py plik.stl [--oczekiwane SZER GL WYS] [--tolerancja MM]
Kod wyjścia: 0 gdy bryła jest szczelna i (jeśli podano) wymiary się zgadzają,
1 gdy nie, 2 przy błędzie wejścia.
"""
import argparse
import json
import math
import struct
import sys


def wczytaj_trojkaty(sciezka):
    with open(sciezka, "rb") as plik:
        dane = plik.read()
    if len(dane) >= 84:
        liczba = struct.unpack_from("<I", dane, 80)[0]
        if 84 + 50 * liczba == len(dane):
            trojkaty = []
            for i in range(liczba):
                wartosci = struct.unpack_from("<12f", dane, 84 + 50 * i)
                trojkaty.append(
                    (wartosci[3:6], wartosci[6:9], wartosci[9:12])
                )
            return trojkaty
    tekst = dane.decode("utf-8", errors="strict")
    wierzcholki = []
    for wiersz in tekst.splitlines():
        czesci = wiersz.split()
        if len(czesci) == 4 and czesci[0] == "vertex":
            wierzcholki.append(tuple(float(c) for c in czesci[1:]))
    if not wierzcholki or len(wierzcholki) % 3:
        raise ValueError("plik nie jest poprawnym STL")
    return [tuple(wierzcholki[i:i + 3]) for i in range(0, len(wierzcholki), 3)]


def klucz(punkt):
    return tuple(round(v, 4) for v in punkt)


def analizuj(trojkaty):
    minimum = [math.inf] * 3
    maksimum = [-math.inf] * 3
    objetosc = 0.0
    pole = 0.0
    krawedzie = {}
    for a, b, c in trojkaty:
        for p in (a, b, c):
            for os in range(3):
                minimum[os] = min(minimum[os], p[os])
                maksimum[os] = max(maksimum[os], p[os])
        objetosc += (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0])
        ) / 6.0
        ab = [b[i] - a[i] for i in range(3)]
        ac = [c[i] - a[i] for i in range(3)]
        iloczyn = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        pole += 0.5 * math.sqrt(sum(v * v for v in iloczyn))
        wierzcholki = [klucz(a), klucz(b), klucz(c)]
        for i in range(3):
            p, q = wierzcholki[i], wierzcholki[(i + 1) % 3]
            kraw = (p, q) if p <= q else (q, p)
            krawedzie[kraw] = krawedzie.get(kraw, 0) + 1
    szczelna = all(liczba == 2 for liczba in krawedzie.values())
    return {
        "trojkaty": len(trojkaty),
        "wymiary_mm": [round(maksimum[i] - minimum[i], 4) for i in range(3)],
        "objetosc_mm3": round(abs(objetosc), 3),
        "pole_powierzchni_mm2": round(pole, 3),
        "szczelna": szczelna,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--oczekiwane", nargs=3, type=float, metavar=("SZER", "GL", "WYS"))
    parser.add_argument("--tolerancja", type=float, default=0.05)
    argumenty = parser.parse_args()
    try:
        wynik = analizuj(wczytaj_trojkaty(argumenty.plik))
    except (OSError, ValueError, struct.error) as blad:
        print(f"Błąd odczytu {argumenty.plik}: {blad}", file=sys.stderr)
        return 2
    zgodne = wynik["szczelna"]
    if argumenty.oczekiwane:
        posortowane = sorted(wynik["wymiary_mm"])
        oczekiwane = sorted(argumenty.oczekiwane)
        zgodne = zgodne and all(
            abs(a - b) <= argumenty.tolerancja for a, b in zip(posortowane, oczekiwane)
        )
    wynik["zgodne"] = zgodne
    print(json.dumps(wynik, ensure_ascii=False))
    return 0 if zgodne else 1


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `openscad` · danaco-id-0024 · plik `scripts/stl-wymiary.py`
