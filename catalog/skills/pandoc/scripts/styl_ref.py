#!/usr/bin/env python3
# skill: pandoc
# danaco-id: danaco-id-0427
# program: pandoc
# plik: scripts/styl_ref.py
"""Firmowy szablon reference.docx dla pandoc: krój we wszystkich stylach, nagłówki, A4, marginesy.

Użycie (interpreter z python-docx): python-biuro styl_ref.py reference.docx wynik.docx ["Krój"]
Usuwa odwołania do krojów motywu (Aptos), bo mają pierwszeństwo przed nazwą kroju i u klienta
z nowym Office dokument wyglądałby inaczej niż w podglądzie. Dodaje styl akapitu „Ramka”.
"""
import sys

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ATRYBUTY_MOTYWU = ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme")


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    dokument = Document(sys.argv[1])
    style = dokument.styles
    kroj = sys.argv[3] if len(sys.argv) > 3 else "DejaVu Sans"
    for styl in style:
        if styl.type in (WD_STYLE_TYPE.PARAGRAPH, WD_STYLE_TYPE.CHARACTER) and styl.name != "Source Code":
            styl.font.name = kroj
    for kroje in style.element.iter(qn("w:rFonts")):
        for atrybut in ATRYBUTY_MOTYWU:
            kroje.attrib.pop(qn(atrybut), None)
        kroje.set(qn("w:ascii"), kroj)
        kroje.set(qn("w:hAnsi"), kroj)
    style["Normal"].font.size = Pt(10.5)
    for nazwa, rozmiar in (("Heading 1", 16), ("Heading 2", 13)):
        style[nazwa].font.size = Pt(rozmiar)
        style[nazwa].font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    if "Ramka" not in [styl.name for styl in style]:
        ramka = style.add_style("Ramka", WD_STYLE_TYPE.PARAGRAPH)
        ramka.base_style = style["Body Text"]
        ramka.font.italic = True
        ramka.paragraph_format.left_indent = Cm(1)
    for sekcja in dokument.sections:
        sekcja.page_width, sekcja.page_height = Cm(21), Cm(29.7)
        sekcja.left_margin = sekcja.right_margin = Cm(2.5)
    dokument.save(sys.argv[2])
    print(f"szablon: {sys.argv[2]} (krój {kroj}, A4, marginesy 2,5 cm)")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pandoc` · danaco-id-0427 · plik `scripts/styl_ref.py`
