# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/ulotka.py
# Ulotka A5 do druku; uruchamiaj przez sklad.sh: ulotka.py WYNIK.pdf "Tytuł" [obraz.png]
import os
import sys
import traceback

import scribus

KATALOG = os.environ.get("SKLAD_KATALOG", os.getcwd())


def sciezka(p: str) -> str:
    return p if os.path.isabs(p) else os.path.join(KATALOG, p)


def skladaj(wynik: str, tytul: str, obraz: str | None) -> None:
    scribus.newDocument((148, 210), (12, 12, 12, 12), scribus.PORTRAIT, 1,
                        scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)
    scribus.defineColorCMYKFloat("Marka", 90, 74, 0, 0)
    tlo = scribus.createRect(-3, -3, 154, 100)
    scribus.setFillColor("Marka", tlo)
    scribus.setLineColor("None", tlo)
    ramka = scribus.createText(12, 110, 124, 30)
    scribus.setText(tytul, ramka)
    if "Inter Bold" in scribus.getFontNames():
        scribus.setFont("Inter Bold", ramka)
    scribus.setFontSize(22, ramka)
    if obraz:
        ramka_obrazu = scribus.createImage(12, 145, 50, 50)
        scribus.loadImage(sciezka(obraz), ramka_obrazu)
        scribus.setScaleImageToFrame(True, True, ramka_obrazu)
    pdf = scribus.PDFfile()
    pdf.file = sciezka(wynik)
    pdf.version = 12
    pdf.resolution = 300
    pdf.useDocBleeds = False
    pdf.bleedt = pdf.bleedb = pdf.bleedl = pdf.bleedr = 3
    pdf.cropMarks = True
    pdf.save()
    scribus.closeDoc()


try:
    skladaj(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
except Exception:
    with open(os.path.join(KATALOG, "sklad-blad.txt"), "w", encoding="utf-8") as plik:
        plik.write(traceback.format_exc())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/ulotka.py`
