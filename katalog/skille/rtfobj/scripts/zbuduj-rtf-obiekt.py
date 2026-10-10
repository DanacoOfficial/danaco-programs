#!/usr/bin/env python3
# skill: rtfobj
# danaco-id: danaco-id-0085
# program: rtfobj
# plik: scripts/zbuduj-rtf-obiekt.py
"""Buduje próbny plik RTF z jednym obiektem OLE 1.0 w \\objdata (bez prawdziwego ładunku).

Użycie:
  zbuduj-rtf-obiekt.py WYJSCIE.rtf pakiet NAZWA_PLIKU TRESC [--zaciemnij]
  zbuduj-rtf-obiekt.py WYJSCIE.rtf klasa NAZWA_KLASY [--zaciemnij]
pakiet: obiekt klasy Package z osadzonym plikiem NAZWA_PLIKU o treści TRESC.
klasa:  obiekt podanej klasy (np. Equation.3) z 32 bajtami zer zamiast danych.
--zaciemnij: wstawia odstępy i nieznane słowa sterujące między cyfry szesnastkowe,
jak w złośliwych RTF, które mylą proste skanery.
"""
import struct
import sys


def cstr(tekst):
    return tekst.encode("latin-1") + b"\0"


def pakiet(nazwa, tresc):
    tymczasowa = cstr("C:\\Temp\\" + nazwa)
    return (struct.pack("<H", 2) + cstr(nazwa) + cstr("C:\\Users\\jan\\" + nazwa)
            + struct.pack("<II", 0x00030000, len(tymczasowa)) + tymczasowa
            + struct.pack("<I", len(tresc)) + tresc)


def ole1(klasa, dane):
    nazwa = cstr(klasa)
    return (struct.pack("<II", 0x0501, 2) + struct.pack("<I", len(nazwa)) + nazwa
            + struct.pack("<II", 0, 0) + struct.pack("<I", len(dane)) + dane)


def zaciemnij(szesnastkowo):
    kawalki = [szesnastkowo[i:i + 6] for i in range(0, len(szesnastkowo), 6)]
    return "\n".join(k + (" {\\*\\danacoxyz} " if n % 3 == 0 else " ") for n, k in enumerate(kawalki))


def main():
    argumenty = [a for a in sys.argv[1:] if a != "--zaciemnij"]
    if len(argumenty) < 3 or argumenty[1] not in ("pakiet", "klasa"):
        sys.exit(__doc__)
    wyjscie, rodzaj = argumenty[0], argumenty[1]
    if rodzaj == "pakiet":
        if len(argumenty) != 4:
            sys.exit(__doc__)
        dane = ole1("Package", pakiet(argumenty[2], argumenty[3].encode("utf-8")))
    else:
        dane = ole1(argumenty[2], b"\0" * 32)
    szesnastkowo = dane.hex()
    if "--zaciemnij" in sys.argv:
        szesnastkowo = zaciemnij(szesnastkowo)
    with open(wyjscie, "w", encoding="ascii") as plik:
        plik.write("{\\rtf1\\ansi{\\object\\objemb{\\*\\objdata " + szesnastkowo + "}}}\n")
    print(wyjscie)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rtfobj` · danaco-id-0085 · plik `scripts/zbuduj-rtf-obiekt.py`
