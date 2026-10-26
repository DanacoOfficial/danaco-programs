#!/usr/bin/env python3
# skill: ffmpeg
# danaco-id: danaco-id-1130
# program: ffmpeg
# plik: scripts/generuj-lut.py
"""Generuje tablicę kolorów 3D (.cube, 33 punkty) z gotowych charakterów: cieple, chlodne, kontrast, wyblakle.

Użycie: generuj-lut.py CHARAKTER WYNIK.cube
Zastosowanie: ffmpeg -i film.mp4 -vf "lut3d=WYNIK.cube:interp=tetrahedral" ...
"""
import sys

ROZMIAR = 33


def wygladz(x):
    return x * x * (3 - 2 * x)


def przytnij(x):
    return min(1.0, max(0.0, x))


def cieple(r, g, b, jasnosc):
    s = wygladz(jasnosc)
    return r * 1.10 + 0.07 * s, g * 1.02, b * 0.86 + 0.06 * (1 - s)


def chlodne(r, g, b, jasnosc):
    s = wygladz(jasnosc)
    return r * 0.90 + 0.03 * (1 - s), g * 1.0, b * 1.10 + 0.05 * s


def kontrast(r, g, b, jasnosc):
    return wygladz(r), wygladz(g), wygladz(b)


def wyblakle(r, g, b, jasnosc):
    szary = jasnosc
    return tuple(0.06 + 0.88 * (0.65 * c + 0.35 * szary) for c in (r, g, b))


CHARAKTERY = {"cieple": cieple, "chlodne": chlodne, "kontrast": kontrast, "wyblakle": wyblakle}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in CHARAKTERY:
        sys.exit("Użycie: generuj-lut.py " + "|".join(CHARAKTERY) + " WYNIK.cube")
    funkcja = CHARAKTERY[sys.argv[1]]
    with open(sys.argv[2], "w", encoding="utf-8") as wyjscie:
        wyjscie.write(f'TITLE "{sys.argv[1]}"\nLUT_3D_SIZE {ROZMIAR}\n')
        for b in range(ROZMIAR):
            for g in range(ROZMIAR):
                for r in range(ROZMIAR):
                    rr, gg, bb = (r / (ROZMIAR - 1), g / (ROZMIAR - 1), b / (ROZMIAR - 1))
                    jasnosc = 0.2126 * rr + 0.7152 * gg + 0.0722 * bb
                    wartosci = (przytnij(c) for c in funkcja(rr, gg, bb, jasnosc))
                    wyjscie.write("{:.5f} {:.5f} {:.5f}\n".format(*wartosci))
    print(f"zapisano: {sys.argv[2]}")


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ffmpeg` · danaco-id-1130 · plik `scripts/generuj-lut.py`
