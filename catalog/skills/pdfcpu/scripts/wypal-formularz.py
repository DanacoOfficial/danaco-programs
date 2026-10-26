#!/usr/bin/env python3
# skill: pdfcpu
# danaco-id: danaco-id-0429
# program: pdfcpu
# plik: scripts/wypal-formularz.py
#
# Zamienia wypełniony formularz AcroForm na stały dokument: wartości pól trafiają na stronę jako tekst
# fontem Roboto-Regular (polskie znaki), pola interaktywne znikają. Dzięki temu wynik wygląda tak samo
# w każdym czytniku i na wydruku, a dane źródłowe nadal są w wypełnionym pliku.
# Użycie: wypal-formularz.py wypelniony.pdf wynik.pdf [--punkty 11]
import argparse
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import pypdf

KROJ = "Roboto-Regular"
KOLOR = "#1F2A37"
ZNACZNIK = "X"


def pdfcpu(*argumenty):
    wynik = subprocess.run(["pdfcpu", *argumenty], capture_output=True, text=True)
    if wynik.returncode != 0:
        sys.exit(f"pdfcpu {argumenty[0]}: {wynik.stderr.strip() or wynik.stdout.strip()}")


def zbierz(czytnik):
    """Lista (strona, x, y, szerokosc, wysokosc, tekst) do nadruku oraz nazwy pól do usunięcia."""
    nadruki, nazwy = [], set()
    for numer, strona in enumerate(czytnik.pages, start=1):
        for odnosnik in strona.get("/Annots", []):
            pole = odnosnik.get_object()
            if pole.get("/Subtype") != "/Widget":
                continue
            rodzic = pole.get("/Parent")
            rodzic = rodzic.get_object() if rodzic else None
            nazwa = str(pole.get("/T") or (rodzic and rodzic.get("/T")) or "")
            nazwy.add(nazwa)
            typ = pole.get("/FT") or (rodzic and rodzic.get("/FT"))
            x0, y0, x1, y1 = (float(v) for v in pole["/Rect"])
            if typ == "/Tx" or typ == "/Ch":
                wartosc = pole.get("/V") if pole.get("/V") is not None else (rodzic and rodzic.get("/V"))
                if wartosc:
                    nadruki.append((numer, x0, y0, x1 - x0, y1 - y0, str(wartosc)))
            elif typ == "/Btn" and str(pole.get("/AS", "/Off")) != "/Off":
                nadruki.append((numer, x0, y0, x1 - x0, y1 - y0, ZNACZNIK))
    return nadruki, nazwy


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("wejscie")
    parser.add_argument("wyjscie")
    parser.add_argument("--punkty", type=float, default=11)
    arg = parser.parse_args()

    czytnik = pypdf.PdfReader(arg.wejscie)
    nadruki, nazwy = zbierz(czytnik)
    if not nazwy:
        sys.exit("brak pól formularza w pliku")

    with tempfile.TemporaryDirectory(dir=Path(arg.wyjscie).resolve().parent) as katalog:
        roboczy = Path(katalog) / "roboczy.pdf"
        shutil.copy(arg.wejscie, roboczy)
        pdfcpu("form", "remove", "--force", str(roboczy), *sorted(nazwy))
        for numer, x, y, szer, wys, tekst in nadruki:
            znakow = max(1, int((szer - 4) / (arg.punkty * 0.52)))
            wiersze = [w for akapit in tekst.split("\n") for w in (textwrap.wrap(akapit, znakow) or [""])]
            for i, wiersz in enumerate(wiersze):
                if not wiersz:
                    continue
                przesuniecie_y = y + wys - arg.punkty * 1.25 * (i + 1) - 1
                opis = (f"fontname:{KROJ}, points:{arg.punkty:g}, pos:bl, off:{x + 2:.1f} {przesuniecie_y:.1f}, "
                        f"scale:1 abs, rot:0, fillcolor:{KOLOR}, aligntext:l")
                pdfcpu("stamp", "add", "--force", "-p", str(numer), "--", wiersz, opis, str(roboczy))
        shutil.move(str(roboczy), arg.wyjscie)
    print(f"ok: {arg.wyjscie} (nadrukowano {len(nadruki)} pól, usunięto {len(nazwy)} pól interaktywnych)")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pdfcpu` · danaco-id-0429 · plik `scripts/wypal-formularz.py`
