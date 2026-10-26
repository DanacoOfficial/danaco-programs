#!/usr/bin/env python3
# skill: docxcompose
# danaco-id: danaco-id-0394
# program: docxcompose
# plik: scripts/polacz_docx.py
"""Łączy pliki DOCX jak docxcompose, z podziałem strony przed każdą dołączaną częścią.

Użycie: python-biuro polacz_docx.py -o wynik.docx master.docx czesc1.docx [czesc2.docx ...]
        [--bez-podzialu] [--zachowaj-style]
Pierwszy plik jest wzorcem stylów, marginesów, nagłówków i stopek całości.
Na końcu wypisuje liczbę akapitów źródeł i wyniku, żeby od razu wykryć zgubioną część.
"""
import argparse
import sys

from docx import Document
from docx.enum.text import WD_BREAK
from docxcompose.composer import Composer


def main():
    parser = argparse.ArgumentParser(description="Łączenie DOCX z podziałem strony.")
    parser.add_argument("-o", "--wynik", required=True)
    parser.add_argument("master")
    parser.add_argument("czesci", nargs="+")
    parser.add_argument("--bez-podzialu", action="store_true", help="bez podziału strony między częściami")
    parser.add_argument("--zachowaj-style", action="store_true", help="odpowiednik --preserve-styles")
    arg = parser.parse_args()

    master = Document(arg.master)
    zrodla = len(master.paragraphs)
    composer = Composer(master, preserve_styles=arg.zachowaj_style)
    for sciezka in arg.czesci:
        czesc = Document(sciezka)
        zrodla += len(czesc.paragraphs)
        if not arg.bez_podzialu:
            master.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        composer.append(czesc)
    composer.save(arg.wynik)

    wynik = len(Document(arg.wynik).paragraphs)
    podzialy = 0 if arg.bez_podzialu else len(arg.czesci)
    print(f"zapisano {arg.wynik}: akapity źródeł {zrodla} + podziały {podzialy} = wynik {wynik}")
    sys.exit(0 if wynik == zrodla + podzialy else 1)


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `docxcompose` · danaco-id-0394 · plik `scripts/polacz_docx.py`
