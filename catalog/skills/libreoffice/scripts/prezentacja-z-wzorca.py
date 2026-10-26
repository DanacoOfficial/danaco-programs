#!/usr/bin/env python3
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/prezentacja-z-wzorca.py
#
# Składa prezentację z planu JSON na wzorcu PPTX: slajdy z układów wzorca, tekst w polach układu, wykres natywny,
# tabela, notatki prelegenta, numer slajdu. Slajdy przykładowe wzorca są usuwane.
# Użycie: python-dokumenty-2 prezentacja-z-wzorca.py PLAN.json WZORZEC.pptx WYNIK.pptx
# Plan: lista slajdów {"uklad": "Title and Content", "tytul": "…", "punkty": ["…"], "podtytul": "…",
#   "wykres": {"kategorie": [..], "wartosci": [..], "seria": "…", "wyroznij": 0, "format": "0.0"},
#   "tabela": [["Naglowek", …], ["wiersz", …]], "notatki": "…"}.
# Układy wzorca: Title Slide, Title and Content, Two Content, Title Only, Section Header, Blank.
import copy
import json
import sys

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
KOLOR_AKCENTU = "0E5A6B"
KOLOR_SERII = "7A949E"
KOLOR_TEKSTU = "17283B"
KOLOR_OSI = "CBD3D9"
KOLOR_TLA_NAGLOWKA = "EEF3F5"


def usun_slajdy(prez):
    lista = prez.slides._sldIdLst
    for wpis in list(lista):
        prez.part.drop_rel(wpis.rId)
        lista.remove(wpis)


def wpisz_punkty(pole, punkty):
    ramka = pole.text_frame
    ramka.text = punkty[0]
    for punkt in punkty[1:]:
        ramka.add_paragraph().text = punkt


def dodaj_wykres(slajd, pole, opis):
    dane = CategoryChartData()
    dane.categories = opis["kategorie"]
    dane.add_series(opis.get("seria", "Wartość"), opis["wartosci"])
    ksztalt = slajd.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, pole.left, pole.top, pole.width, pole.height, dane)
    pole._element.getparent().remove(pole._element)
    wykres = ksztalt.chart
    wykres.has_legend = False
    wykres.has_title = False
    wykres.font.size = Pt(12)
    wykres.font.name = "Calibri"
    wykres.plots[0].gap_width = 60
    wykres.plots[0].has_data_labels = True
    etykiety = wykres.plots[0].data_labels
    etykiety.font.size = Pt(13)
    etykiety.font.bold = True
    etykiety.font.color.rgb = RGBColor.from_string(KOLOR_TEKSTU)
    etykiety.number_format = opis.get("format", "0.0")
    etykiety.number_format_is_linked = False
    seria = wykres.plots[0].series[0]
    seria.format.fill.solid()
    seria.format.fill.fore_color.rgb = RGBColor.from_string(KOLOR_SERII)
    wyroznij = opis.get("wyroznij")
    if wyroznij is not None:
        punkt = seria.points[wyroznij]
        punkt.format.fill.solid()
        punkt.format.fill.fore_color.rgb = RGBColor.from_string(KOLOR_AKCENTU)
    wykres.value_axis.visible = False
    wykres.value_axis.has_major_gridlines = False
    wykres.category_axis.format.line.color.rgb = RGBColor.from_string(KOLOR_OSI)
    wykres.category_axis.tick_labels.font.size = Pt(13)


def _liczba(tekst):
    znaki = str(tekst).replace(" ", "").replace(",", "").replace(".", "").replace("%", "")
    return znaki.lstrip("+-").isdigit()


def linie_komorki(komorka):
    wlasciwosci = komorka._tc.get_or_add_tcPr()
    for strona in ("lnL", "lnR", "lnT", "lnB"):
        for stara in wlasciwosci.findall(f"{{{A_NS}}}{strona}"):
            wlasciwosci.remove(stara)
    for numer, strona in enumerate(("lnL", "lnR", "lnT", "lnB")):
        linia = etree.Element(f"{{{A_NS}}}{strona}")
        if strona == "lnB":
            linia.set("w", "12700")
            wypelnienie = etree.SubElement(linia, f"{{{A_NS}}}solidFill")
            etree.SubElement(wypelnienie, f"{{{A_NS}}}srgbClr").set("val", KOLOR_OSI)
        else:
            linia.set("w", "0")
            etree.SubElement(linia, f"{{{A_NS}}}noFill")
        wlasciwosci.insert(numer, linia)


def dodaj_tabele(slajd, wiersze):
    kolumn = len(wiersze[0])
    ksztalt = slajd.shapes.add_table(len(wiersze), kolumn, Inches(0.9), Inches(2.1), Inches(11.53),
                                     Inches(0.6 * len(wiersze)))
    tabela = ksztalt.table
    tabela.horz_banding = False
    liczbowe = {k for k in range(kolumn) if all(_liczba(w[k]) for w in wiersze[1:])}
    for r, dane in enumerate(wiersze):
        tabela.rows[r].height = Inches(0.6)
        for k, tekst in enumerate(dane):
            komorka = tabela.cell(r, k)
            komorka.text = str(tekst)
            akapit = komorka.text_frame.paragraphs[0]
            akapit.font.size = Pt(18)
            akapit.font.bold = r == 0
            akapit.font.color.rgb = RGBColor.from_string(KOLOR_TEKSTU)
            akapit.alignment = PP_ALIGN.RIGHT if k in liczbowe else PP_ALIGN.LEFT
            komorka.vertical_anchor = MSO_ANCHOR.MIDDLE
            komorka.fill.solid()
            komorka.fill.fore_color.rgb = RGBColor.from_string(KOLOR_TLA_NAGLOWKA if r == 0 else "FFFFFF")
            linie_komorki(komorka)


def numer_slajdu(slajd):
    for pole in slajd.slide_layout.placeholders:
        if pole.placeholder_format.type == PP_PLACEHOLDER.SLIDE_NUMBER:
            slajd.shapes._spTree.append(copy.deepcopy(pole._element))
            return


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as plik:
        plan = json.load(plik)
    prez = Presentation(sys.argv[2])
    uklady = {u.name: u for u in prez.slide_layouts}
    usun_slajdy(prez)
    for opis in plan:
        nazwa = opis.get("uklad", "Title and Content")
        slajd = prez.slides.add_slide(uklady[nazwa])
        slajd.shapes.title.text = opis["tytul"]
        pola = [p for p in slajd.placeholders if p.placeholder_format.idx in (1, 2)]
        if opis.get("podtytul") and pola:
            pola[0].text = opis["podtytul"]
        elif opis.get("punkty") and pola:
            wpisz_punkty(pola[0], opis["punkty"])
        if opis.get("wykres"):
            miejsce = pola[1] if len(pola) > 1 else pola[0]
            dodaj_wykres(slajd, miejsce, opis["wykres"])
        if opis.get("tabela"):
            dodaj_tabele(slajd, opis["tabela"])
        if opis.get("notatki"):
            slajd.notes_slide.notes_text_frame.text = opis["notatki"]
        for pole in list(slajd.placeholders):
            if pole.has_text_frame and not pole.text_frame.text.strip() and pole.placeholder_format.type not in (
                    PP_PLACEHOLDER.SLIDE_NUMBER, PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.DATE, PP_PLACEHOLDER.TITLE,
                    PP_PLACEHOLDER.CENTER_TITLE):
                pole._element.getparent().remove(pole._element)
        if nazwa not in ("Title Slide", "Section Header"):
            numer_slajdu(slajd)
    prez.save(sys.argv[3])
    print(f"zapisano {sys.argv[3]}, slajdów: {len(plan)}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/prezentacja-z-wzorca.py`
