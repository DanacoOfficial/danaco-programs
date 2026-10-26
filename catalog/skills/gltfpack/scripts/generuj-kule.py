#!/usr/bin/env python3
# skill: gltfpack
# danaco-id: danaco-id-0019
# program: gltfpack
# plik: scripts/generuj-kule.py
"""Tworzy w bieżącym katalogu model próbny: kula.obj, kula.mtl i tekstura.png.

Model ma siatkę długości i szerokości geograficznej z normalnymi i współrzędnymi
tekstury oraz materiał z teksturą PNG, dzięki czemu przepisy mogą sprawdzać
kompresję geometrii, tekstur i uproszczenie siatki bez plików spoza paczki.
"""
import argparse
import math
import struct
import zlib


def zbuduj_obj(dlugosc, szerokosc):
    wierzcholki = []
    tekstura = []
    for j in range(szerokosc + 1):
        theta = math.pi * j / szerokosc
        for i in range(dlugosc + 1):
            phi = 2 * math.pi * i / dlugosc
            x = math.sin(theta) * math.cos(phi)
            y = math.cos(theta)
            z = math.sin(theta) * math.sin(phi)
            wierzcholki.append((x, y, z))
            tekstura.append((i / dlugosc, 1 - j / szerokosc))
    wiersze = ["mtllib kula.mtl"]
    wiersze += ["v %.6f %.6f %.6f" % p for p in wierzcholki]
    wiersze += ["vt %.6f %.6f" % p for p in tekstura]
    wiersze += ["vn %.6f %.6f %.6f" % p for p in wierzcholki]
    wiersze.append("usemtl powierzchnia")
    for j in range(szerokosc):
        for i in range(dlugosc):
            a = j * (dlugosc + 1) + i + 1
            b = a + 1
            c = a + dlugosc + 1
            d = c + 1
            wiersze.append("f %d/%d/%d %d/%d/%d %d/%d/%d" % (a, a, a, c, c, c, b, b, b))
            wiersze.append("f %d/%d/%d %d/%d/%d %d/%d/%d" % (b, b, b, c, c, c, d, d, d))
    return "\n".join(wiersze) + "\n"


def blok_png(typ, dane):
    blok = struct.pack(">I", len(dane)) + typ + dane
    return blok + struct.pack(">I", zlib.crc32(typ + dane) & 0xFFFFFFFF)


def zbuduj_png(bok):
    surowe = bytearray()
    for y in range(bok):
        surowe.append(0)
        for x in range(bok):
            surowe += bytes((x * 255 // bok, y * 255 // bok, (x ^ y) & 255))
    naglowek = struct.pack(">IIBBBBB", bok, bok, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + blok_png(b"IHDR", naglowek)
        + blok_png(b"IDAT", zlib.compress(bytes(surowe), 6))
        + blok_png(b"IEND", b"")
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dlugosc", type=int, default=64, help="liczba podziałów w poziomie")
    parser.add_argument("--szerokosc", type=int, default=32, help="liczba podziałów w pionie")
    parser.add_argument("--tekstura", type=int, default=512, help="bok tekstury w pikselach")
    argumenty = parser.parse_args()
    with open("kula.obj", "w", encoding="utf-8") as plik:
        plik.write(zbuduj_obj(argumenty.dlugosc, argumenty.szerokosc))
    with open("kula.mtl", "w", encoding="utf-8") as plik:
        plik.write("newmtl powierzchnia\nKd 1 1 1\nmap_Kd tekstura.png\n")
    with open("tekstura.png", "wb") as plik:
        plik.write(zbuduj_png(argumenty.tekstura))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gltfpack` · danaco-id-0019 · plik `scripts/generuj-kule.py`
