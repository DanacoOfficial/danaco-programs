#!/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python3
# skill: tifffile
# danaco-id: danaco-id-0995
# program: tifffile
# plik: scripts/metadane-tiff.py
"""Raport stron pliku TIFF: kształt, typ, bity, kompresja, tryb koloru i rozdzielczość, z progami jakości.

Użycie: metadane-tiff.py PLIK [--min-dpi N] [--bezstratnie]
Kod wyjścia: 0 plik spełnia progi, 1 naruszenie progu, 2 błąd odczytu lub użycia.
"""
import argparse
import sys

import tifffile

KOMPRESJE_STRATNE = {"JPEG", "OJPEG", "JPEGXL", "WEBP"}


def dpi_strony(strona):
    """Zwraca rozdzielczość w dpi i nazwę jednostki; None, gdy brak znacznika."""
    znacznik = strona.tags.get("XResolution")
    if znacznik is None:
        return None, "brak"
    licznik, mianownik = znacznik.value
    wartosc = licznik / mianownik if mianownik else 0.0
    jednostka = strona.tags.get("ResolutionUnit")
    nazwa = jednostka.value.name if jednostka is not None else "brak"
    if nazwa == "CENTIMETER":
        wartosc *= 2.54
    return wartosc, nazwa


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--min-dpi", type=float, default=0.0, help="najmniejsza dopuszczalna rozdzielczość")
    parser.add_argument("--bezstratnie", action="store_true", help="traktuj kompresję stratną jako naruszenie")
    argumenty = parser.parse_args()

    try:
        plik = tifffile.TiffFile(argumenty.plik)
    except (OSError, tifffile.TiffFileError) as blad:
        print(f"BŁĄD: nie można odczytać {argumenty.plik}: {blad}", file=sys.stderr)
        sys.exit(2)

    naruszenia = []
    with plik:
        print(f"stron: {len(plik.pages)}, serii: {len(plik.series)}")
        for numer, strona in enumerate(plik.pages, 1):
            dpi, jednostka = dpi_strony(strona)
            opis_dpi = f"dpi {dpi:g} ({jednostka})" if dpi is not None else "dpi brak"
            kompresja = strona.compression.name
            print(f"{numer}: {strona.shape} {strona.dtype} {strona.bitspersample} bit "
                  f"{kompresja} {strona.photometric.name} {opis_dpi}")
            if argumenty.min_dpi and (dpi is None or dpi < argumenty.min_dpi):
                naruszenia.append(f"strona {numer}: za niska rozdzielczość lub brak ({opis_dpi}), wymagane {argumenty.min_dpi:g}")
            if argumenty.min_dpi and jednostka == "NONE":
                naruszenia.append(f"strona {numer}: jednostka rozdzielczości NONE, dpi niejednoznaczne")
            if argumenty.bezstratnie and kompresja in KOMPRESJE_STRATNE:
                naruszenia.append(f"strona {numer}: kompresja stratna {kompresja}")

    for wiersz in naruszenia:
        print(f"NARUSZENIE: {wiersz}")
    sys.exit(1 if naruszenia else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tifffile` · danaco-id-0995 · plik `scripts/metadane-tiff.py`
