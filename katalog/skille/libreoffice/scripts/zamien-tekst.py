#!/usr/bin/env python3
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/zamien-tekst.py
#
# Zamiana tekstu w DOCX, PPTX i XLSX bezpośrednio w XML: tekst rozbity na kilka przebiegów (run) jest
# znajdowany, a formatowanie zostaje; wszystkie pozostałe części pliku są kopiowane bez zmian.
# Użycie: python-dokumenty-2 zamien-tekst.py WE WY WZORZEC ZAMIENNIK [--regex]
#         python-dokumenty-2 zamien-tekst.py WE WY --mapa mapa.json [--regex]   (mapa: {"wzorzec": "zamiennik"})
# Spacja we wzorcu zwykłym pasuje także do twardej spacji (U+00A0); w trybie --regex użyj \s.
# Kod 0: co najmniej jedna zamiana; 1: nic nie znaleziono; 2: błędne użycie. Liczby zamian idą na stdout.
import json
import re
import sys
import zipfile
from lxml import etree

NS = {
    "docx": ("http://schemas.openxmlformats.org/wordprocessingml/2006/main", "p", "t",
             ("word/document.xml", "word/header", "word/footer", "word/footnotes", "word/endnotes")),
    "pptx": ("http://schemas.openxmlformats.org/drawingml/2006/main", "p", "t",
             ("ppt/slides/slide", "ppt/notesSlides/notesSlide", "ppt/charts/chart")),
    "xlsx": ("http://schemas.openxmlformats.org/spreadsheetml/2006/main", "si", "t", ("xl/sharedStrings.xml",)),
}
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def zamien_w_akapicie(wezly, wzorzec, zamiennik, regex):
    teksty = [w.text or "" for w in wezly]
    pelny = "".join(teksty)
    if regex:
        wyrazenie, tworz = wzorzec, lambda m: m.expand(zamiennik)
    else:
        wyrazenie = re.escape(wzorzec).replace("\\ ", "[ \u00a0]")
        tworz = lambda m: zamiennik
    trafienia = [(m.start(), m.end(), tworz(m)) for m in re.finditer(wyrazenie, pelny)] if wzorzec else []
    granice, poczatek = [], 0
    for tekst in teksty:
        granice.append((poczatek, poczatek + len(tekst)))
        poczatek += len(tekst)
    for start, koniec, nowy in reversed(trafienia):
        pierwszy = next((i for i, (a, b) in enumerate(granice) if a <= start < b or (start == b and i == len(granice) - 1)), None)
        if pierwszy is None:
            continue
        zachowany_koniec = ""
        for i in range(pierwszy, len(teksty)):
            a, b = granice[i]
            od, do = max(start, a) - a, min(koniec, b) - a
            if i == pierwszy:
                przod = teksty[i][:od]
                zachowany_koniec = teksty[i][do:] if koniec <= b else ""
                teksty[i] = przod + nowy + zachowany_koniec
            elif a < koniec:
                teksty[i] = teksty[i][:od] + teksty[i][do:]
            if b >= koniec:
                break
    for wezel, tekst in zip(wezly, teksty):
        if (wezel.text or "") != tekst:
            wezel.text = tekst
            wezel.set(XML_SPACE, "preserve")
    return len(trafienia)


def przetworz_czesc(dane, rodzaj, mapa, regex, zliczenia):
    przestrzen, znacznik_akapitu, znacznik_tekstu, _ = NS[rodzaj]
    korzen = etree.fromstring(dane)
    for akapit in korzen.iter(f"{{{przestrzen}}}{znacznik_akapitu}"):
        wezly = [w for w in akapit.iter(f"{{{przestrzen}}}{znacznik_tekstu}")
                 if not any(p.tag.endswith(("}rPh", "}instrText")) for p in w.iterancestors())]
        if not wezly:
            continue
        for wzorzec, zamiennik in mapa.items():
            zliczenia[wzorzec] = zliczenia.get(wzorzec, 0) + zamien_w_akapicie(wezly, wzorzec, zamiennik, regex)
    return etree.tostring(korzen, xml_declaration=True, encoding="UTF-8", standalone=True)


def main():
    argumenty = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] != "--mapa"]
    regex = "--regex" in sys.argv
    if "--mapa" in sys.argv:
        with open(sys.argv[sys.argv.index("--mapa") + 1], encoding="utf-8") as f:
            mapa = json.load(f)
    elif len(argumenty) >= 4:
        mapa = {argumenty[2]: argumenty[3]}
    else:
        sys.exit(__doc__)
    if len(argumenty) < 2:
        sys.exit(__doc__)
    we, wy = argumenty[0], argumenty[1]
    rodzaj = we.rsplit(".", 1)[-1].lower()
    if rodzaj not in NS:
        print("obsługiwane formaty: DOCX, PPTX, XLSX", file=sys.stderr)
        sys.exit(2)
    zliczenia = {}
    with zipfile.ZipFile(we) as zrodlo, zipfile.ZipFile(wy, "w") as cel:
        for pozycja in zrodlo.infolist():
            dane = zrodlo.read(pozycja.filename)
            if pozycja.filename.endswith(".xml") and pozycja.filename.startswith(NS[rodzaj][3]):
                dane = przetworz_czesc(dane, rodzaj, mapa, regex, zliczenia)
            cel.writestr(pozycja, dane, compress_type=pozycja.compress_type)
    for wzorzec, ile in zliczenia.items():
        print(f"{ile:5d}  {wzorzec!r}")
    sys.exit(0 if sum(zliczenia.values()) else 1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/zamien-tekst.py`
