#!/usr/bin/env python3
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/przyklad-zly-dokument.py
#
# Dokument z typowymi wadami plików od klientów: styl Normal wszędzie, nagłówki pogrubieniem, ręczne
# punktory, puste akapity, krój Aptos, tabela bez nagłówka, obraz bez opisu. Materiał do ćwiczeń.
# Użycie: python-dokumenty-2 przyklad-zly-dokument.py WYNIK.docx
import io
import sys

from docx import Document
from docx.shared import Mm, Pt, RGBColor
from PIL import Image, ImageDraw


def obraz_slupkowy():
    obraz = Image.new("RGB", (900, 360), "white")
    rysunek = ImageDraw.Draw(obraz)
    for i, wysokosc in enumerate((120, 150, 190, 260)):
        x = 90 + i * 200
        rysunek.rectangle([x, 330 - wysokosc, x + 120, 330], fill=(40, 90, 160))
    bufor = io.BytesIO()
    obraz.save(bufor, "PNG")
    bufor.seek(0)
    return bufor


def akapit(doc, tekst, rozmiar=11, pogrubienie=False, kolor=None, kroj="Aptos"):
    a = doc.add_paragraph()
    r = a.add_run(tekst)
    r.font.name = kroj
    r.font.size = Pt(rozmiar)
    r.bold = pogrubienie
    if kolor:
        r.font.color.rgb = RGBColor.from_string(kolor)
    return a


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    doc = Document()
    sekcja = doc.sections[0]
    sekcja.page_width, sekcja.page_height = Mm(210), Mm(297)
    sekcja.left_margin = sekcja.right_margin = Mm(18)
    akapit(doc, "RAPORT  KWARTALNY", 22, True, "FF0000")
    akapit(doc, "Sprzedaż - III kwartał 2026")
    akapit(doc, "")
    akapit(doc, "")
    akapit(doc, "1. Wprowadzenie", 16, True)
    akapit(doc, 'Raport opisuje wyniki sprzedaży w "trzecim kwartale" 2026 roku  oraz stan zamówień w Łodzi i w Gdańsku.')
    akapit(doc, "")
    akapit(doc, "2. Wyniki", 16, True)
    akapit(doc, "Sprzedaż według kwartałów", 13, True)
    akapit(doc, "Po spadku w pierwszym kwartale sprzedaż rośnie od trzech kwartałów z rzędu. Najsilniej wzrosły "
                "zamówienia na usługi serwisowe, które stanowią obecnie 41% przychodów.")
    doc.add_paragraph().add_run().add_picture(obraz_slupkowy(), width=Mm(120))
    akapit(doc, "Rysunek 1. Sprzedaż w mln zł")
    akapit(doc, "Tabela 1. Przychody według linii produktowych")
    tabela = doc.add_table(rows=3, cols=3)
    tabela.style = "Table Grid"
    for i, wiersz in enumerate((("Linia", "Przychód", "Udział"), ("Usługi", "19,8", "41%"), ("Urządzenia", "16,3", "34%"))):
        for k, tekst in enumerate(wiersz):
            tabela.cell(i, k).text = tekst
    akapit(doc, "")
    akapit(doc, "3. Przyczyny opóźnień", 16, True)
    akapit(doc, "- brak części od dwóch dostawców,")
    akapit(doc, "- zmiany zakresu zgłoszone przez klientów,")
    akapit(doc, "- wydłużony czas odbioru technicznego.")
    akapit(doc, "4. Rekomendacje", 16, True)
    akapit(doc, "1) zatwierdzić drugiego dostawcę;")
    akapit(doc, "2) ustalić okno zmian zakresu;")
    akapit(doc, "3) przydzielić budżet na nowych klientów.")
    doc.save(sys.argv[1])


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/przyklad-zly-dokument.py`
