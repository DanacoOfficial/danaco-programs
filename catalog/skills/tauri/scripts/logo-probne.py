#!/usr/bin/env python3
# skill: tauri | danaco-id: danaco-id-0897 | program: tauri | plik: scripts/logo-probne.py
"""Zapisuje jednolity PNG RGBA (domyślnie 1024 x 1024) jako źródło do tauri icon.

Użycie: logo-probne.py [PLIK.png] [BOK]. Kolor to nieprzezroczysty #6366F1; plik powstaje bez
zależności (zlib i struct z biblioteki standardowej), więc działa w każdym środowisku Pythona.
"""
import struct
import sys
import zlib

plik = sys.argv[1] if len(sys.argv) > 1 else "logo.png"
bok = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
wiersz = b"\x00" + bytes([0x63, 0x66, 0xF1, 255]) * bok
dane = zlib.compress(wiersz * bok)


def blok(typ, tresc):
    return struct.pack(">I", len(tresc)) + typ + tresc + struct.pack(">I", zlib.crc32(typ + tresc) & 0xFFFFFFFF)


naglowek = struct.pack(">IIBBBBB", bok, bok, 8, 6, 0, 0, 0)
with open(plik, "wb") as f:
    f.write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", naglowek) + blok(b"IDAT", dane) + blok(b"IEND", b""))
print(f"{plik}: {bok}x{bok}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
