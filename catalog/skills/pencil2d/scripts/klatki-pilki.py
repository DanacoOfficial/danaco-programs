#!/usr/bin/env python3
# skill: pencil2d
# danaco-id: danaco-id-1151
# program: pencil2d
# plik: scripts/klatki-pilki.py
"""klatki-pilki.py KATALOG [--klatek 24] [--szer 480] [--wys 270] [--kolor ff5a36] [--tlo fff4dc]

Rysuje klatki PNG skaczącej piłki z ściśnięciem i rozciągnięciem oraz cieniem: materiał do zbuduj-pclx.py
i próby całego toru (klatki -> projekt Pencil2D -> MP4). Bez zależności poza biblioteką standardową.
Odstępy między pozycjami rosną przy zbliżaniu do ziemi (przyspieszenie), a w punkcie styku piłka się spłaszcza.
"""
import argparse
import math
import os
import struct
import sys
import zlib


def zapisz_png(sciezka, szer, wys, wiersze):
    surowe = b"".join(b"\x00" + bytes(w) for w in wiersze)

    def blok(typ, dane):
        return struct.pack(">I", len(dane)) + typ + dane + struct.pack(">I", zlib.crc32(typ + dane))

    with open(sciezka, "wb") as plik:
        plik.write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", struct.pack(">IIBBBBB", szer, wys, 8, 2, 0, 0, 0))
                   + blok(b"IDAT", zlib.compress(surowe)) + blok(b"IEND", b""))


def kolor_z_hex(tekst):
    if len(tekst) != 6:
        raise ValueError(f"kolor {tekst} ma mieć 6 cyfr szesnastkowych")
    return tuple(int(tekst[i:i + 2], 16) for i in (0, 2, 4))


def rysuj(szer, wys, klatka, liczba, kolor, tlo):
    ziemia = int(wys * 0.82)
    promien = wys * 0.09
    faza = klatka / liczba
    wysokosc = 4 * faza * (1 - faza)
    skok = (ziemia - promien) - wysokosc * wys * 0.55
    blisko = max(0.0, 1 - wysokosc * 6)
    ax, ay = promien * (1 + 0.45 * blisko), promien * (1 - 0.35 * blisko)
    if blisko == 0:
        rozciagniecie = 0.12
        ax, ay = promien * (1 - rozciagniecie * 0.5), promien * (1 + rozciagniecie)
    cx = szer * (0.15 + 0.7 * faza)
    cy = min(skok, ziemia - ay)
    rzad_tla = list(tlo) * szer
    rzad_ziemi = list((tlo[0] - 30, tlo[1] - 30, tlo[2] - 30)) * szer
    wiersze = [rzad_tla[:] if y < ziemia else rzad_ziemi[:] for y in range(wys)]
    cien_szer = promien * 1.3 * (1 - 0.5 * wysokosc)
    for y in range(ziemia, min(wys, ziemia + int(promien * 0.35))):
        for x in range(max(0, int(cx - cien_szer)), min(szer, int(cx + cien_szer))):
            if ((x - cx) / cien_szer) ** 2 + ((y - ziemia - promien * 0.12) / (promien * 0.2)) ** 2 < 1:
                wiersze[y][3 * x:3 * x + 3] = [max(0, c - 70) for c in tlo]
    for y in range(max(0, int(cy - ay) - 1), min(wys, int(cy + ay) + 2)):
        for x in range(max(0, int(cx - ax) - 1), min(szer, int(cx + ax) + 2)):
            pokrycie = sum(1 for dx in (0.25, 0.75) for dy in (0.25, 0.75)
                           if ((x + dx - cx) / ax) ** 2 + ((y + dy - cy) / ay) ** 2 <= 1) / 4
            if pokrycie:
                tlo_px = wiersze[y][3 * x:3 * x + 3]
                wiersze[y][3 * x:3 * x + 3] = [round(k * pokrycie + t * (1 - pokrycie)) for k, t in zip(kolor, tlo_px)]
    return wiersze


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("katalog")
    parser.add_argument("--klatek", type=int, default=24)
    parser.add_argument("--szer", type=int, default=480)
    parser.add_argument("--wys", type=int, default=270)
    parser.add_argument("--kolor", default="ff5a36")
    parser.add_argument("--tlo", default="fff4dc")
    a = parser.parse_args()
    try:
        kolor, tlo = kolor_z_hex(a.kolor), kolor_z_hex(a.tlo)
    except ValueError as blad:
        sys.exit(f"błąd: {blad}")
    os.makedirs(a.katalog, exist_ok=True)
    for i in range(a.klatek):
        zapisz_png(os.path.join(a.katalog, f"{i + 1:04d}.png"), a.szer, a.wys, rysuj(a.szer, a.wys, i, a.klatek, kolor, tlo))
    print(f"zapisano {a.klatek} klatek {a.szer}x{a.wys} w {a.katalog}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pencil2d` · danaco-id-1151 · plik `scripts/klatki-pilki.py`
