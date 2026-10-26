#!/usr/bin/env python3
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/md-do-szablonu.py
#
# Markdown do DOCX w stylach wzorca z assets/: nagłówki w Heading 1-3 (numerowane przez styl), listy w stylach
# listy, tabele w stylu "Tabela dane", obrazy z opisem, cudzysłowy polskie. Markdown czyta pandoc (drzewo JSON),
# dokument składa python-docx na wzorcu, więc styl i numeracja pochodzą z wzorca, a nie z domyślnego szablonu.
# Użycie: python-dokumenty-2 md-do-szablonu.py DOKUMENT.md SZABLON.docx WYNIK.docx [--stopka "tekst"]
# Stopka wzorca raportu dostaje tytuł dokumentu (albo tekst z --stopka) i zostawia numer strony.
# Metadane YAML: title, subtitle, author, date trafiają do stylów Title, Subtitle i Metadane.
# Nagłówek z klasą {.unnumbered} dostaje styl "Nagłówek bez numeru". Obraz: ![opis](plik.png).
import json
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

CUDZYSLOW = {"DoubleQuote": ("„", "”"), "SingleQuote": ("»", "«")}


def tekst_inline(wezly):
    wynik = []
    for w in wezly:
        t, c = w["t"], w.get("c")
        if t == "Str":
            wynik.append(c)
        elif t in ("Space", "SoftBreak"):
            wynik.append(" ")
        elif t == "LineBreak":
            wynik.append("\n")
        elif t in ("Emph", "Strong", "Underline", "Strikeout", "Superscript", "Subscript", "SmallCaps"):
            wynik.append(tekst_inline(c))
        elif t == "Quoted":
            otwarcie, zamkniecie = CUDZYSLOW[c[0]["t"]]
            wynik.append(otwarcie + tekst_inline(c[1]) + zamkniecie)
        elif t in ("Code", "Math"):
            wynik.append(c[1])
        elif t == "Link":
            wynik.append(tekst_inline(c[1]))
        elif t == "Span":
            wynik.append(tekst_inline(c[1]))
    return "".join(wynik)


def dodaj_odsylacz(akapit, adres, tekst, pogrubienie, kursywa):
    id_relacji = akapit.part.relate_to(adres, RT.HYPERLINK, is_external=True)
    odsylacz = OxmlElement("w:hyperlink")
    odsylacz.set(qn("r:id"), id_relacji)
    przebieg = OxmlElement("w:r")
    wlasciwosci = OxmlElement("w:rPr")
    kolor = OxmlElement("w:color")
    kolor.set(qn("w:val"), "0E5A6B")
    podkreslenie = OxmlElement("w:u")
    podkreslenie.set(qn("w:val"), "single")
    if pogrubienie:
        wlasciwosci.append(OxmlElement("w:b"))
    if kursywa:
        wlasciwosci.append(OxmlElement("w:i"))
    wlasciwosci.append(kolor)
    wlasciwosci.append(podkreslenie)
    przebieg.append(wlasciwosci)
    tresc = OxmlElement("w:t")
    tresc.text = tekst
    tresc.set(qn("xml:space"), "preserve")
    przebieg.append(tresc)
    odsylacz.append(przebieg)
    akapit._p.append(odsylacz)


def zapisz_inline(akapit, wezly, pogrubienie=False, kursywa=False):
    bufor = []

    def oproznij():
        if bufor:
            przebieg = akapit.add_run("".join(bufor))
            przebieg.bold = True if pogrubienie else None
            przebieg.italic = True if kursywa else None
            bufor.clear()

    for w in wezly:
        t, c = w["t"], w.get("c")
        if t in ("Str", "Space", "SoftBreak", "Quoted", "Math"):
            bufor.append(tekst_inline([w]))
            continue
        oproznij()
        if t == "LineBreak":
            akapit.add_run().add_break()
        elif t == "Code":
            przebieg = akapit.add_run(c[1])
            przebieg.font.name = "Consolas"
        elif t == "Strong":
            zapisz_inline(akapit, c, True, kursywa)
        elif t == "Emph":
            zapisz_inline(akapit, c, pogrubienie, True)
        elif t == "Link":
            dodaj_odsylacz(akapit, c[2][0], tekst_inline(c[1]), pogrubienie, kursywa)
        elif t in ("Span", "Underline", "Strikeout", "SmallCaps", "Superscript", "Subscript"):
            zapisz_inline(akapit, c[1] if t == "Span" else c, pogrubienie, kursywa)
    oproznij()


def blok_tekstu(blok):
    return tekst_inline(blok["c"]) if blok["t"] in ("Para", "Plain") else ""


def dodaj_tabele(doc, blok):
    _, opis, kolumny, naglowek, tresci, _ = blok["c"]
    wiersze_naglowka = naglowek[1]
    wiersze = [(w, True) for w in wiersze_naglowka]
    for korpus in tresci:
        wiersze += [(w, False) for w in korpus[3]]
    liczba_kolumn = len(kolumny)
    tab = doc.add_table(rows=len(wiersze), cols=liczba_kolumn)
    tab.style = doc.styles["Tabela dane"]
    tab.autofit = False
    szerokosc = (doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin)
    for i, (wiersz, jest_naglowkiem) in enumerate(wiersze):
        for k, komorka in enumerate(wiersz[1]):
            wyrownanie = kolumny[k][0]["t"]
            akapit = tab.cell(i, k).paragraphs[0]
            akapit.style = doc.styles["Tabela liczba" if wyrownanie == "AlignRight" else "Tabela tekst"]
            tekst = " ".join(blok_tekstu(b) for b in komorka[4])
            akapit.add_run(tekst)
            tab.cell(i, k).width = int(szerokosc / liczba_kolumn)
        tr = tab.rows[i]._tr
        tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        if jest_naglowkiem:
            tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    return tab


def dodaj_liste(doc, blok, numerowana, poziom=0):
    elementy = blok["c"][1] if numerowana else blok["c"]
    styl = ("List Number" if numerowana else "List Bullet") + (" 2" if poziom else "")
    for element in elementy:
        for wnuk in element:
            if wnuk["t"] in ("Para", "Plain"):
                zapisz_inline(doc.add_paragraph(style=doc.styles[styl]), wnuk["c"])
            elif wnuk["t"] in ("BulletList", "OrderedList"):
                dodaj_liste(doc, wnuk, wnuk["t"] == "OrderedList", min(poziom + 1, 1))


def dodaj_obraz(doc, blok_obrazu, katalog):
    atrybuty, opis, (adres, tytul) = blok_obrazu["c"]
    sciezka = Path(adres) if Path(adres).is_absolute() else katalog / adres
    if not sciezka.exists():
        raise FileNotFoundError(f"brak obrazu {adres}")
    akapit = doc.add_paragraph()
    akapit.paragraph_format.keep_with_next = True
    szerokosc = doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin
    akapit.add_run().add_picture(str(sciezka), width=int(szerokosc * 0.9))
    cel = akapit._p.xpath(".//wp:docPr")[0]
    cel.set("descr", tekst_inline(opis))
    if tytul:
        cel.set("title", tytul)
    return tekst_inline(opis)


def przetworz(doc, bloki, katalog):
    for blok in bloki:
        t = blok["t"]
        if t == "Header":
            poziom, (_, klasy, _), wezly = blok["c"]
            nazwa = "Nagłówek bez numeru" if "unnumbered" in klasy else f"Heading {min(poziom, 3)}"
            zapisz_inline(doc.add_paragraph(style=doc.styles[nazwa]), wezly)
        elif t in ("Para", "Plain"):
            pojedynczy_obraz = [w for w in blok["c"] if w["t"] == "Image"]
            if pojedynczy_obraz and len(blok["c"]) == 1:
                opis = dodaj_obraz(doc, pojedynczy_obraz[0], katalog)
                podpis = doc.add_paragraph(style=doc.styles["Caption"])
                podpis.add_run(opis)
            else:
                zapisz_inline(doc.add_paragraph(), blok["c"])
        elif t == "BulletList":
            dodaj_liste(doc, blok, False)
        elif t == "OrderedList":
            dodaj_liste(doc, blok, True)
        elif t == "BlockQuote":
            for wnuk in blok["c"]:
                if wnuk["t"] in ("Para", "Plain"):
                    zapisz_inline(doc.add_paragraph(style=doc.styles["Wyróżnienie"]), wnuk["c"])
        elif t == "Table":
            opis_tabeli = " ".join(blok_tekstu(b) for b in blok["c"][1][1])
            if opis_tabeli:
                zapisz_inline(doc.add_paragraph(style=doc.styles["Podpis tabeli"]), [{"t": "Str", "c": opis_tabeli}])
            dodaj_tabele(doc, blok)
            doc.add_paragraph().paragraph_format.space_after = 0
        elif t == "HorizontalRule":
            continue
        elif t == "CodeBlock":
            akapit = doc.add_paragraph()
            akapit.add_run(blok["c"][1]).font.name = "Consolas"
        elif t == "Div":
            przetworz(doc, blok["c"][1], katalog)


def main():
    pozycyjne = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] != "--stopka"]
    if len(pozycyjne) < 3:
        sys.exit(__doc__)
    opcje = {"--stopka": sys.argv[sys.argv.index("--stopka") + 1]} if "--stopka" in sys.argv else {}
    zrodlo, szablon, wynik = Path(pozycyjne[0]), pozycyjne[1], pozycyjne[2]
    drzewo = json.loads(subprocess.run(["pandoc", str(zrodlo), "-f", "markdown+smart", "-t", "json"],
                                       capture_output=True, text=True, check=True).stdout)
    doc = Document(szablon)
    cialo = doc.element.body
    for element in list(cialo.iterchildren())[:-1]:
        cialo.remove(element)
    meta = drzewo["meta"]

    def pole(nazwa):
        wartosc = meta.get(nazwa)
        if not wartosc:
            return ""
        if wartosc["t"] == "MetaInlines":
            return tekst_inline(wartosc["c"])
        if wartosc["t"] == "MetaList":
            return ", ".join(tekst_inline(e["c"]) for e in wartosc["c"] if e["t"] == "MetaInlines")
        return ""

    if pole("title"):
        doc.add_paragraph(pole("title"), style=doc.styles["Title"])
        doc.core_properties.title = pole("title")
    if pole("subtitle"):
        doc.add_paragraph(pole("subtitle"), style=doc.styles["Subtitle"])
    linia = " · ".join(x for x in (pole("author"), pole("date")) if x)
    if linia:
        doc.add_paragraph(linia, style=doc.styles["Metadane"])
    przetworz(doc, drzewo["blocks"], zrodlo.resolve().parent)
    stopka = opcje.get("--stopka", pole("title"))
    akapit_stopki = doc.sections[0].footer.paragraphs[0] if doc.sections[0].footer.paragraphs else None
    if stopka and akapit_stopki is not None and akapit_stopki.runs and "\tStrona" in akapit_stopki.runs[0].text:
        akapit_stopki.runs[0].text = f"{stopka}\tStrona "
    doc.save(wynik)
    print(f"zapisano {wynik}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/md-do-szablonu.py`
