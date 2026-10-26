#!/usr/bin/env python3
# skill: epubcheck
# danaco-id: danaco-id-0399
# program: epubcheck
# plik: scripts/epub_probny.py
"""Buduje minimalny poprawny EPUB 3 (albo rozpakowany katalog) do prób walidacji.

Użycie: python3 epub_probny.py wynik.epub [--wada uuid|nav|data]
        python3 epub_probny.py katalog --katalog
--wada uuid wpisuje niepoprawny UUID identyfikatora (ostrzeżenie OPF-085), nav usuwa spis treści
z manifestu (błąd RSC-005), data wpisuje datę modyfikacji w złym formacie (błąd RSC-005).
"""
import argparse
import pathlib
import zipfile

CONTAINER = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles><rootfile full-path="EPUB/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
"""

OPF = """<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="pl">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="uid">{uid}</dc:identifier>
    <dc:title>Poradnik próbny</dc:title>
    <dc:language>pl</dc:language>
    <meta property="dcterms:modified">{data}</meta>
  </metadata>
  <manifest>
    {nav}<item id="r1" href="rozdzial1.xhtml" media-type="application/xhtml+xml"/>
  </manifest>
  <spine><itemref idref="r1"/></spine>
</package>
"""

NAV = """<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="pl" xml:lang="pl">
<head><title>Spis treści</title></head>
<body><nav epub:type="toc"><ol><li><a href="rozdzial1.xhtml">Rozdział pierwszy</a></li></ol></nav></body>
</html>
"""

ROZDZIAL = """<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" lang="pl" xml:lang="pl">
<head><title>Rozdział pierwszy</title></head>
<body><h1>Rozdział pierwszy</h1><p>Zażółć gęślą jaźń.</p></body>
</html>
"""


def pliki(wada):
    nav = "" if wada == "nav" else (
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>\n    ')
    data = "10.10.2026" if wada == "data" else "2026-10-10T00:00:00Z"
    uid = "urn:uuid:zly-numer" if wada == "uuid" else "urn:uuid:3b1f0c52-6a0e-4d6b-9a55-0c2d8c6e1a01"
    wynik = {"META-INF/container.xml": CONTAINER, "EPUB/package.opf": OPF.format(nav=nav, data=data, uid=uid),
             "EPUB/rozdzial1.xhtml": ROZDZIAL}
    if wada != "nav":
        wynik["EPUB/nav.xhtml"] = NAV
    return wynik


def main():
    parser = argparse.ArgumentParser(description="Minimalny EPUB 3 do prób epubcheck.")
    parser.add_argument("wynik")
    parser.add_argument("--wada", choices=["uuid", "nav", "data"])
    parser.add_argument("--katalog", action="store_true", help="zapisz rozpakowany katalog EPUB")
    arg = parser.parse_args()

    if arg.katalog:
        baza = pathlib.Path(arg.wynik)
        (baza / "mimetype").parent.mkdir(parents=True, exist_ok=True)
        (baza / "mimetype").write_text("application/epub+zip", encoding="ascii")
        for nazwa, tresc in pliki(arg.wada).items():
            (baza / nazwa).parent.mkdir(parents=True, exist_ok=True)
            (baza / nazwa).write_text(tresc, encoding="utf-8")
    else:
        with zipfile.ZipFile(arg.wynik, "w") as epub:
            epub.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
            for nazwa, tresc in pliki(arg.wada).items():
                epub.writestr(nazwa, tresc, compress_type=zipfile.ZIP_DEFLATED)
    print(f"zapisano {arg.wynik}" + (f" (wada: {arg.wada})" if arg.wada else ""))


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `epubcheck` · danaco-id-0399 · plik `scripts/epub_probny.py`
