#!/usr/bin/env python3
# skill: danaco-preflight
# danaco-id: danaco-id-0389
# program: danaco-preflight
# plik: scripts/pdf-probny.py
"""Buduje jednostronicowy PDF A4 do prób preflightu z wybranymi cechami druku.

Uruchamiaj interpreterem środowiska python-druk (pikepdf, Pillow):
  python-druk pdf-probny.py WYNIK.pdf [--spad MM] [--rgb|--cmyk] [--ppi N] [--farba PROC]
                                      [--intent ICC] [--pdfx] [--tekst]
--spad MM    dodaje TrimBox (A4) i BleedBox większy o MM z każdej strony; bez niej ramek brak
--rgb/--cmyk obraz 50 x 50 mm w RGB albo CMYK; --ppi rozdzielczość obrazu (domyślnie 300)
--farba PROC pokrycie CMYK obrazu w procentach na kanał (domyślnie 60, czyli TAC 240)
--intent ICC OutputIntent GTS_PDFX z osadzonym profilem; --pdfx znacznik GTS_PDFXVersion PDF/X-3:2003
--tekst      tekst krojem Helvetica bez osadzenia (nieosadzony font)
"""
import argparse
import zlib

import pikepdf
from PIL import Image

MM = 72 / 25.4
A4 = (595.276, 841.89)


def obraz(pdf, tryb, ppi, farba):
    bok = round(50 / 25.4 * ppi)
    if tryb == "rgb":
        im = Image.new("RGB", (bok, bok), (200, 30, 30))
        cs = pikepdf.Name.DeviceRGB
    else:
        v = round(farba / 100 * 255)
        im = Image.new("CMYK", (bok, bok), (v, v, v, v))
        cs = pikepdf.Name.DeviceCMYK
    strumien = pikepdf.Stream(pdf, zlib.compress(im.tobytes()))
    strumien.Type = pikepdf.Name.XObject
    strumien.Subtype = pikepdf.Name.Image
    strumien.Width = bok
    strumien.Height = bok
    strumien.ColorSpace = cs
    strumien.BitsPerComponent = 8
    strumien.Filter = pikepdf.Name.FlateDecode
    return strumien


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("wynik")
    p.add_argument("--spad", type=float)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--rgb", action="store_true")
    g.add_argument("--cmyk", action="store_true")
    p.add_argument("--ppi", type=int, default=300)
    p.add_argument("--farba", type=float, default=60)
    p.add_argument("--intent")
    p.add_argument("--pdfx", action="store_true")
    p.add_argument("--tekst", action="store_true")
    a = p.parse_args()

    pdf = pikepdf.new()
    strona = pdf.add_blank_page(page_size=A4)
    zasoby = pikepdf.Dictionary()
    tresc = b""
    if a.rgb or a.cmyk:
        zasoby.XObject = pikepdf.Dictionary(Im1=obraz(pdf, "rgb" if a.rgb else "cmyk", a.ppi, a.farba))
        bok = 50 * MM
        tresc += f"q {bok:.2f} 0 0 {bok:.2f} 100 500 cm /Im1 Do Q\n".encode()
    if a.tekst:
        zasoby.Font = pikepdf.Dictionary(F1=pdf.make_indirect(pikepdf.Dictionary(
            Type=pikepdf.Name.Font, Subtype=pikepdf.Name.Type1, BaseFont=pikepdf.Name.Helvetica)))
        tresc += b"BT /F1 24 Tf 100 400 Td (Oferta) Tj ET\n"
    strona.obj.Resources = zasoby
    strona.obj.Contents = pdf.make_stream(tresc)
    if a.spad is not None:
        s = a.spad * MM
        strona.obj.TrimBox = pikepdf.Array([0, 0, A4[0], A4[1]])
        strona.obj.BleedBox = pikepdf.Array([-s, -s, A4[0] + s, A4[1] + s])
        strona.obj.MediaBox = pikepdf.Array([-s, -s, A4[0] + s, A4[1] + s])
    if a.intent:
        with open(a.intent, "rb") as f:
            icc = pikepdf.Stream(pdf, f.read())
        icc.N = 4
        pdf.Root.OutputIntents = pikepdf.Array([pikepdf.Dictionary(
            Type=pikepdf.Name.OutputIntent, S=pikepdf.Name.GTS_PDFX,
            OutputConditionIdentifier=pikepdf.String("Custom"), DestOutputProfile=icc)])
    if a.pdfx:
        pdf.docinfo[pikepdf.Name.GTS_PDFXVersion] = pikepdf.String("PDF/X-3:2003")
    pdf.save(a.wynik)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-preflight` · danaco-id-0389 · plik `scripts/pdf-probny.py`
