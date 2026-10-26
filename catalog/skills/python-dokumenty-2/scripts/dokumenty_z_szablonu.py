#!/usr/bin/env python3
# skill: python-dokumenty-2
# danaco-id: danaco-id-0438
# program: python-dokumenty-2
# plik: scripts/dokumenty_z_szablonu.py
"""Seria dokumentów DOCX z szablonu docxtpl (Jinja2) i listy rekordów JSON.

Użycie: python-dokumenty-2 dokumenty_z_szablonu.py szablon.docx dane.json KATALOG [--pole-nazwy numer]
dane.json to lista obiektów; każdy daje KATALOG/<wartość pola nazwy>.docx (ukośniki zamienione na -).
Po zapisie sprawdza, czy w dokumencie nie zostały znaczniki {{ }} ani {% %}; kod 1, gdy zostały.
"""
import argparse
import json
import pathlib
import re
import sys

from docx import Document
from docxtpl import DocxTemplate

ZNACZNIK = re.compile(r"\{\{|\}\}|\{%|%\}")


def teksty(sciezka):
    dokument = Document(sciezka)
    yield from (p.text for p in dokument.paragraphs)
    for tabela in dokument.tables:
        for wiersz in tabela.rows:
            yield from (k.text for k in wiersz.cells)


def main():
    parser = argparse.ArgumentParser(description="Seria DOCX z szablonu docxtpl.")
    parser.add_argument("szablon")
    parser.add_argument("dane")
    parser.add_argument("katalog")
    parser.add_argument("--pole-nazwy", default="numer")
    arg = parser.parse_args()

    rekordy = json.load(open(arg.dane, encoding="utf-8"))
    katalog = pathlib.Path(arg.katalog)
    katalog.mkdir(parents=True, exist_ok=True)
    kod = 0
    for nr, rekord in enumerate(rekordy, start=1):
        nazwa = str(rekord.get(arg.pole_nazwy, nr)).replace("/", "-")
        wynik = katalog / f"{nazwa}.docx"
        szablon = DocxTemplate(arg.szablon)
        szablon.render(rekord)
        szablon.save(wynik)
        resztki = [t for t in teksty(wynik) if ZNACZNIK.search(t)]
        if resztki:
            print(f"{wynik}: pozostały znaczniki: {resztki[:3]}", file=sys.stderr)
            kod = 1
        else:
            print(f"zapisano {wynik}")
    sys.exit(kod)


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-dokumenty-2` · danaco-id-0438 · plik `scripts/dokumenty_z_szablonu.py`
