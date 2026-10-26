#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/miejsce-na-tekst.py
"""Wskazuje w obrazie okna najspokojniejsze pod nagłówek: mało uwagi widza, mało krawędzi, stała jasność, możliwy kontrast tekstu.

Użycie: python-ocena miejsce-na-tekst.py OBRAZ [--okno 0.5,0.25] [--ile 3] [--rysuj PODGLAD.png]
--okno to szerokość i wysokość okna jako ułamek obrazu. Wynik TSV: x, y, szer, wys, uwaga, krawedzie, odchylenie, kontrast_bialy, kontrast_czarny,
wynik (niżej lepiej), najlepszy_tekst. Progi: kontrast 4,5 dla tekstu zwykłego i 3 dla nagłówka od 24 px (references/mapa-uwagi.md).
"""
import argparse
import importlib.util
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

SCIEZKA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ocena-ekranu.py")
specyfikacja = importlib.util.spec_from_file_location("ocena_ekranu", SCIEZKA)
ocena_ekranu = importlib.util.module_from_spec(specyfikacja)
specyfikacja.loader.exec_module(ocena_ekranu)


def parametry():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("obraz")
    parser.add_argument("--okno", default="0.5,0.25")
    parser.add_argument("--ile", type=int, default=3)
    parser.add_argument("--rysuj")
    return parser.parse_args()


def main():
    argumenty = parametry()
    okno = tuple(float(x) for x in argumenty.okno.split(","))
    ile, rysuj = argumenty.ile, argumenty.rysuj
    sciezka = argumenty.obraz
    rgb = np.asarray(Image.open(sciezka).convert("RGB"))
    wys, szer = rgb.shape[:2]
    uwaga = ocena_ekranu.mapy_uwagi([sciezka])[sciezka]
    szare = rgb.mean(axis=2)
    krawedz = np.hypot(ndimage.sobel(szare, 0), ndimage.sobel(szare, 1)) > 60
    lum = ocena_ekranu.luminancja(rgb)
    ow, oh = int(szer * okno[0]), int(wys * okno[1])
    krok = max(4, min(szer, wys) // 24)
    kandydaci = []
    for y in range(0, wys - oh + 1, krok):
        for x in range(0, szer - ow + 1, krok):
            u = float(uwaga[y:y + oh, x:x + ow].mean())
            k = float(krawedz[y:y + oh, x:x + ow].mean())
            o = float(szare[y:y + oh, x:x + ow].std() / 255)
            mediana = float(np.median(lum[y:y + oh, x:x + ow]))
            bialy = 1.05 / (mediana + 0.05)
            czarny = (mediana + 0.05) / 0.05
            wynik = u + 4 * k + 2 * o
            kandydaci.append((wynik, x, y, u, k, o, bialy, czarny))
    kandydaci.sort()
    wybrane = []
    for kandydat in kandydaci:
        if all(abs(kandydat[1] - w[1]) >= ow // 2 or abs(kandydat[2] - w[2]) >= oh // 2 for w in wybrane):
            wybrane.append(kandydat)
        if len(wybrane) == ile:
            break
    print("x\ty\tszer\twys\tuwaga\tkrawedzie\todchylenie\tkontrast_bialy\tkontrast_czarny\twynik\tnajlepszy_tekst")
    for wynik, x, y, u, k, o, b, c in wybrane:
        print(f"{x}\t{y}\t{ow}\t{oh}\t{u:.3f}\t{k:.3f}\t{o:.3f}\t{b:.2f}\t{c:.2f}\t{wynik:.3f}\t{'biały' if b >= c else 'czarny'}")
    if rysuj:
        podglad = Image.open(sciezka).convert("RGB")
        rysunek = ImageDraw.Draw(podglad)
        for numer, (_, x, y, *_r) in enumerate(wybrane, 1):
            rysunek.rectangle((x, y, x + ow, y + oh), outline=(255, 0, 80), width=3)
            rysunek.text((x + 6, y + 4), str(numer), fill=(255, 0, 80))
        podglad.save(rysuj)


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/miejsce-na-tekst.py`
