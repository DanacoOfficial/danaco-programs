#!/usr/bin/env python3
# skill: cargo-packager · danaco-id: danaco-id-0658 · program: cargo-packager · plik: scripts/ikona-png.py
"""Tworzy kwadratowe ikony PNG w jednolitym kolorze (bez zewnętrznych bibliotek).

Użycie: ikona-png.py KATALOG [ROZMIAR ...]   (domyślnie 32 i 128)
Wynik: KATALOG/<N>x<N>.png dla każdego rozmiaru.
"""
import os
import struct
import sys
import zlib

KOLOR = bytes([30, 90, 160])


def fragment(typ, dane):
    suma = zlib.crc32(typ + dane) & 0xFFFFFFFF
    return struct.pack(">I", len(dane)) + typ + dane + struct.pack(">I", suma)


def zapisz_png(sciezka, bok):
    wiersz = b"\x00" + KOLOR * bok
    naglowek = struct.pack(">IIBBBBB", bok, bok, 8, 2, 0, 0, 0)
    tresc = b"\x89PNG\r\n\x1a\n" + fragment(b"IHDR", naglowek)
    tresc += fragment(b"IDAT", zlib.compress(wiersz * bok)) + fragment(b"IEND", b"")
    with open(sciezka, "wb") as plik:
        plik.write(tresc)


def main():
    if len(sys.argv) < 2:
        sys.exit("użycie: ikona-png.py KATALOG [ROZMIAR ...]")
    katalog = sys.argv[1]
    rozmiary = [int(r) for r in sys.argv[2:]] or [32, 128]
    os.makedirs(katalog, exist_ok=True)
    for bok in rozmiary:
        sciezka = os.path.join(katalog, f"{bok}x{bok}.png")
        zapisz_png(sciezka, bok)
        print(sciezka)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
