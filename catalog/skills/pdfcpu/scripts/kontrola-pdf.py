#!/usr/bin/env python3
# skill: pdfcpu
# danaco-id: danaco-id-0429
# program: pdfcpu
# plik: scripts/kontrola-pdf.py
#
# Kontrola wyniku operacji na PDF: walidacja, liczba i format stron, obecność fraz (z polskimi znakami),
# wartości pól formularza, zrzuty stron PNG i arkusz podglądu do obejrzenia narzędziem Read.
# Użycie: kontrola-pdf.py wynik.pdf [--katalog kw] [--ppi 80] [--stron N] [--fraza "tekst" ...]
#         [--pole nazwa=wartosc ...] [--bez-pol]
# Kod wyjścia: 0 = brak błędów, 1 = błąd (szczegóły w wierszach "blad:").
import argparse
import subprocess
import sys
from pathlib import Path

import pypdf
from PIL import Image


def uruchom(*polecenie):
    return subprocess.run(polecenie, capture_output=True, text=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("plik")
    parser.add_argument("--katalog", default="kontrola-pdf")
    parser.add_argument("--ppi", type=int, default=80)
    parser.add_argument("--stron", type=int)
    parser.add_argument("--fraza", action="append", default=[])
    parser.add_argument("--pole", action="append", default=[])
    parser.add_argument("--bez-pol", action="store_true", help="oczekuj braku pól interaktywnych")
    arg = parser.parse_args()

    bledy = []
    plik = Path(arg.plik)
    katalog = Path(arg.katalog)
    katalog.mkdir(parents=True, exist_ok=True)

    walidacja = uruchom("pdfcpu", "validate", "-q", str(plik))
    if walidacja.returncode != 0:
        bledy.append(f"walidacja relaxed: {(walidacja.stderr or walidacja.stdout).strip()[:200]}")
    print(f"walidacja: {'ok' if walidacja.returncode == 0 else 'BŁĄD'}")

    czytnik = pypdf.PdfReader(str(plik))
    stron = len(czytnik.pages)
    rozmiary = {(round(float(s.mediabox.width)), round(float(s.mediabox.height))) for s in czytnik.pages}
    print(f"strony: {stron}, formaty (pt): {sorted(rozmiary)}")
    if arg.stron is not None and stron != arg.stron:
        bledy.append(f"liczba stron {stron}, oczekiwano {arg.stron}")

    tekst = uruchom("mutool", "draw", "-q", "-F", "txt", "-o", "-", str(plik)).stdout
    for fraza in arg.fraza:
        trafienie = fraza in tekst
        print(f"fraza {fraza!r}: {'jest' if trafienie else 'BRAK'}")
        if not trafienie:
            bledy.append(f"brak frazy {fraza!r}")

    pola = czytnik.get_fields() or {}
    if arg.bez_pol and pola:
        bledy.append(f"zostało {len(pola)} pól interaktywnych")
    for para in arg.pole:
        nazwa, _, oczekiwane = para.partition("=")
        wartosc = pola.get(nazwa, {}).get("/V")
        wartosc = str(wartosc).lstrip("/") if wartosc is not None else None
        print(f"pole {nazwa}: {wartosc!r}")
        if wartosc != oczekiwane:
            bledy.append(f"pole {nazwa}: {wartosc!r}, oczekiwano {oczekiwane!r}")

    zrzut = uruchom("mutool", "draw", "-q", "-r", str(arg.ppi), "-o", str(katalog / "strona-%d.png"), str(plik))
    miniatury = sorted(katalog.glob("strona-*.png"), key=lambda p: int(p.stem.split("-")[1]))
    if zrzut.returncode != 0 or len(miniatury) != stron:
        bledy.append("zrzuty stron: liczba plików PNG różna od liczby stron")
    obrazy = [Image.open(p).convert("RGB") for p in miniatury[:12]]
    if obrazy:
        kolumny = min(4, len(obrazy))
        wysokosc = max(o.height for o in obrazy)
        szerokosc = max(o.width for o in obrazy)
        wiersze = (len(obrazy) + kolumny - 1) // kolumny
        arkusz = Image.new("RGB", (kolumny * szerokosc, wiersze * wysokosc), "#D8DCE2")
        for i, obraz in enumerate(obrazy):
            arkusz.paste(obraz, ((i % kolumny) * szerokosc, (i // kolumny) * wysokosc))
        arkusz.thumbnail((2400, 2400))
        arkusz.save(katalog / "arkusz.png")
    print(f"zrzuty: {katalog}/strona-N.png, arkusz: {katalog}/arkusz.png")

    for blad in bledy:
        print(f"blad: {blad}")
    print(f"podsumowanie: błędów {len(bledy)}")
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pdfcpu` · danaco-id-0429 · plik `scripts/kontrola-pdf.py`
