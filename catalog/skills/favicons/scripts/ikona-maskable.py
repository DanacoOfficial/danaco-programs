#!/danaco-nexus/danaco-programs/bin/python-druk
# skill: favicons
# danaco-id: danaco-id-0554
# program: favicons
# plik: scripts/ikona-maskable.py
"""Ikona PWA „maskable”: znak SVG na pełnym tle marki i kontrola strefy bezpiecznej (koło 80% boku).

Użycie:
  ikona-maskable.py ZNAK.svg '#TLO' WYNIK.png [--bok 512] [--udzial 0.6]
  ikona-maskable.py --sprawdz IKONA.png [...]
Kod wyjścia: 0 — treść w strefie bezpiecznej, 1 — wychodzi poza strefę, 2 — błąd wejścia.
"""
import argparse
import io
import sys

import cairosvg
from PIL import Image


def strefa(sciezka):
    obraz = Image.open(sciezka).convert("RGBA")
    szer, wys = obraz.size
    tlo = obraz.getpixel((0, 0))
    piksele = obraz.load()
    cx, cy, promien = szer / 2, wys / 2, 0.4 * szer
    najdalej = 0.0
    for y in range(wys):
        for x in range(szer):
            if sum(abs(a - b) for a, b in zip(piksele[x, y], tlo)) > 30:
                najdalej = max(najdalej, ((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2) ** 0.5)
    dobrze = najdalej <= promien
    werdykt = "OK" if dobrze else "WYCHODZI POZA STREFE"
    print(f"{sciezka}: najdalszy piksel treści {najdalej:.0f} px od środka, strefa {promien:.0f} px -> {werdykt}")
    return dobrze


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("pliki", nargs="+")
    p.add_argument("--sprawdz", action="store_true", help="tylko kontrola strefy podanych PNG")
    p.add_argument("--bok", type=int, default=512)
    p.add_argument("--udzial", type=float, default=0.6, help="szerokość znaku jako część boku (0.4–0.75)")
    a = p.parse_args()
    if a.sprawdz:
        sys.exit(0 if all(strefa(f) for f in a.pliki) else 1)
    if len(a.pliki) != 3:
        p.error("podaj ZNAK.svg '#TLO' WYNIK.png")
    znak, kolor, wynik = a.pliki
    try:
        png = cairosvg.svg2png(url=znak, output_width=round(a.bok * a.udzial))
    except (OSError, ValueError) as blad:
        print(f"nie można odczytać {znak}: {blad}", file=sys.stderr)
        sys.exit(2)
    rysunek = Image.open(io.BytesIO(png)).convert("RGBA")
    plotno = Image.new("RGBA", (a.bok, a.bok), kolor)
    plotno.alpha_composite(rysunek, ((a.bok - rysunek.width) // 2, (a.bok - rysunek.height) // 2))
    plotno.convert("RGB").save(wynik)
    sys.exit(0 if strefa(wynik) else 1)


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `favicons` · danaco-id-0554 · plik `scripts/ikona-maskable.py`
