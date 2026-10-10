#!/usr/bin/env python3
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/przelej-do-szablonu.py
#
# Przelewa treść słabo sformatowanego DOCX do szablonu ze stylami: nagłówki, listy, tabele i obrazy trafiają do
# stylów szablonu, a krój, rozmiar i kolor wpisane ręcznie przepadają. Zostają pogrubienia i kursywa w tekście.
# Użycie: python-dokumenty-2 przelej-do-szablonu.py ZRODLO.docx SZABLON.docx WYNIK.docx [--plan] [--mapa mapa.json]
#   --plan  tylko wypisuje klasyfikację każdego akapitu (nagłówek, lista, opis, zwykły) i niczego nie zapisuje.
#   --mapa  plik JSON {"naglowek1": "Heading 1", "lista": "List Bullet", ...} nadpisujący nazwy stylów szablonu.
#   --stopka "tekst"  tekst stopki zamiast tytułu dokumentu (stopka wzorca raportu zachowuje numer strony).
# Pomija i zgłasza: przypisy, pola (spis treści, numery stron), pola formularza, komentarze, obrazy zakotwiczone.
import io
import json
import re
import sys

from docx import Document
from docx.shared import Emu
from docx.table import Table
from docx.text.paragraph import Paragraph

STYLE = {"tytul": "Title", "podtytul": "Subtitle", "naglowek1": "Heading 1", "naglowek2": "Heading 2",
         "naglowek3": "Heading 3", "lista": "List Bullet", "lista2": "List Bullet 2", "numerowana": "List Number",
         "opis_rysunku": "Caption", "opis_tabeli": "Podpis tabeli", "zwykly": "Normal", "tabela": "Tabela dane",
         "tabela_tekst": "Tabela tekst", "tabela_liczba": "Tabela liczba"}
STYLE_OGOLNE = {"Normal", "Body Text", "Default Paragraph Font", "List Paragraph", "Standard"}
PUNKTOR = re.compile(r"^\s*([-•–·▪●○]|\*)\s+")
NUMER = re.compile(r"^\s*(\d{1,2}[.)]|[a-z]\))\s+")
NUMER_NAGLOWKA = re.compile(r"^\s*\d+(\.\d+)*[.)]?\s+")
OPIS_RYSUNKU = re.compile(r"^(Rysunek|Rys\.|Wykres|Zdjęcie|Figure)\s*\d+\s*[.:]", re.I)
OPIS_TABELI = re.compile(r"^(Tabela|Tab\.|Table)\s*\d+\s*[.:]", re.I)
LICZBA = re.compile(r"^[+\-−]?\d[\d\s .,]*\s*(%|zł|PLN|EUR|USD|mln|tys\.)?$")


def numpr_akapitu(akapit):
    ppr = akapit._p.pPr
    if ppr is not None and ppr.numPr is not None and ppr.numPr.numId is not None:
        return ppr.numPr
    styl = akapit.style
    while styl is not None:
        sppr = styl.element.pPr
        if sppr is not None and sppr.numPr is not None and sppr.numPr.numId is not None:
            return sppr.numPr
        styl = styl.base_style
    return None


W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def numeracja_rodzaj(doc, akapit):
    numpr = numpr_akapitu(akapit)
    if numpr is None or akapit.style.name.startswith("Heading"):
        return None
    numeracja = doc.part.numbering_part.element
    poziom = numpr.ilvl.val if numpr.ilvl is not None else 0
    for num in numeracja.num_lst:
        if num.numId != numpr.numId.val:
            continue
        for abstrakt in numeracja.findall("{*}abstractNum"):
            if abstrakt.get(W_NS + "abstractNumId") != str(num.abstractNumId.val):
                continue
            for lvl in abstrakt.findall("{*}lvl"):
                if lvl.get(W_NS + "ilvl") == str(poziom):
                    fmt = lvl.find("{*}numFmt")
                    punktor = fmt is not None and fmt.get(W_NS + "val") == "bullet"
                    return ("punkty" if punktor else "liczby"), poziom
    return "punkty", 0


def rozmiar_akapitu(akapit):
    rozmiary = [r.font.size.pt for r in akapit.runs if r.font.size and r.text.strip()]
    if rozmiary:
        return max(rozmiary)
    styl = akapit.style
    while styl is not None:
        if styl.font.size:
            return styl.font.size.pt
        styl = styl.base_style
    return None


def klasyfikuj(doc, akapit, rozmiar_tekstu, numer_niepustego, style_celu):
    tekst = akapit.text.strip()
    nazwa = akapit.style.name
    ma_obraz = bool(akapit._p.xpath(".//w:drawing"))
    if ma_obraz:
        return "obraz"
    if not tekst:
        return "pusty"
    if nazwa in style_celu and nazwa not in STYLE_OGOLNE and akapit.text.strip():
        return "styl:" + nazwa
    if nazwa == "Title":
        return "tytul"
    if nazwa == "Subtitle":
        return "podtytul"
    if nazwa.startswith("Heading") and nazwa.split()[-1].isdigit():
        return "naglowek" + nazwa.split()[-1]
    lista = numeracja_rodzaj(doc, akapit)
    if lista:
        rodzaj, poz = lista
        return ("lista2" if poz else "lista") if rodzaj == "punkty" else "numerowana"
    przebiegi = [r for r in akapit.runs if r.text.strip()]
    tylko_pogrubione = bool(przebiegi) and all(
        r.bold or (r.font.bold is None and akapit.style.font.bold) for r in przebiegi)
    rozmiar = rozmiar_akapitu(akapit) or rozmiar_tekstu
    if numer_niepustego == 1 and tylko_pogrubione and rozmiar >= rozmiar_tekstu * 1.7 and len(tekst) <= 120:
        return "tytul"
    if numer_niepustego == 2 and not tylko_pogrubione and len(tekst) <= 120 and not tekst.endswith("."):
        return "podtytul"
    if tylko_pogrubione and len(tekst) <= 90 and not tekst.endswith((".", ":", ";", ",")):
        return "naglowek?" + str(rozmiar)
    if PUNKTOR.match(tekst):
        return "lista"
    if NUMER.match(tekst) and len(tekst) < 400:
        return "numerowana"
    if OPIS_TABELI.match(tekst) and len(tekst) < 160:
        return "opis_tabeli"
    if OPIS_RYSUNKU.match(tekst) and len(tekst) < 160:
        return "opis_rysunku"
    return "zwykly"


def typowy_rozmiar(doc):
    licznik = {}
    for a in doc.paragraphs:
        for r in a.runs:
            if r.font.size and len(r.text) > 20:
                licznik[r.font.size.pt] = licznik.get(r.font.size.pt, 0) + len(r.text)
    return max(licznik, key=licznik.get) if licznik else 11.0


def kopiuj_przebiegi(zrodlo, cel, usun_znak=None):
    pierwszy = True
    for przebieg in zrodlo.runs:
        tekst = przebieg.text
        if not tekst:
            continue
        if pierwszy and usun_znak:
            tekst = usun_znak.sub("", tekst, count=1)
            pierwszy = False
        nowy = cel.add_run(tekst)
        if przebieg.bold:
            nowy.bold = True
        if przebieg.italic:
            nowy.italic = True
        if przebieg.underline:
            nowy.underline = True


def dodaj_obraz(doc_zrodlo, akapit_zrodlo, doc_cel, styl):
    for inline in akapit_zrodlo._p.xpath(".//wp:inline"):
        osadzony = inline.xpath(".//a:blip/@r:embed")
        if not osadzony:
            continue
        czesc = doc_zrodlo.part.related_parts[osadzony[0]]
        szerokosc = Emu(int(inline.xpath("./wp:extent/@cx")[0]))
        akapit = doc_cel.add_paragraph()
        akapit.paragraph_format.keep_with_next = True
        akapit.add_run().add_picture(io.BytesIO(czesc.blob), width=szerokosc)
        opis = inline.xpath("./wp:docPr")[0]
        nowy_opis = akapit._p.xpath(".//wp:docPr")[0]
        for atrybut in ("descr", "title"):
            if opis.get(atrybut):
                nowy_opis.set(atrybut, opis.get(atrybut))
        return True
    return False


def przelej_tabele(tabela, doc_cel, styl):
    wiersze = [[komorka.text.strip() for komorka in wiersz.cells] for wiersz in tabela.rows]
    kolumn = max(len(w) for w in wiersze)
    liczbowe = [
        k for k in range(kolumn)
        if len(wiersze) > 1 and all(LICZBA.match(w[k]) for w in wiersze[1:] if k < len(w) and w[k])
        and any(k < len(w) and w[k] for w in wiersze[1:])]
    nowa = doc_cel.add_table(rows=len(wiersze), cols=kolumn)
    nowa.style = doc_cel.styles[styl["tabela"]]
    for i, dane in enumerate(wiersze):
        for k in range(kolumn):
            komorka = nowa.cell(i, k)
            akapit = komorka.paragraphs[0]
            akapit.style = doc_cel.styles[styl["tabela_liczba"] if k in liczbowe else styl["tabela_tekst"]]
            akapit.add_run(dane[k] if k < len(dane) else "")
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    nowa.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for wiersz in nowa.rows:
        wiersz._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    return nowa


def elementy(doc):
    for dziecko in doc.element.body.iterchildren():
        if dziecko.tag.endswith("}p"):
            yield Paragraph(dziecko, doc)
        elif dziecko.tag.endswith("}tbl"):
            yield Table(dziecko, doc)


def main():
    argumenty = [a for i, a in enumerate(sys.argv[1:], 1)
                 if not a.startswith("--") and sys.argv[i - 1] not in ("--mapa", "--stopka")]
    opcje = {"--stopka": sys.argv[sys.argv.index("--stopka") + 1]} if "--stopka" in sys.argv else {}
    plan = "--plan" in sys.argv
    if len(argumenty) < (1 if plan else 3):
        sys.exit(__doc__)
    styl = dict(STYLE)
    if "--mapa" in sys.argv:
        with open(sys.argv[sys.argv.index("--mapa") + 1], encoding="utf-8") as f:
            styl.update(json.load(f))
    zrodlo = Document(argumenty[0])
    rozmiar_tekstu = typowy_rozmiar(zrodlo)
    cel = None
    if not plan:
        cel = Document(argumenty[1])
        tresc = cel.element.body
        for dziecko in list(tresc.iterchildren()):
            if not dziecko.tag.endswith("}sectPr"):
                tresc.remove(dziecko)
    zliczone = {}
    uwagi = []
    korpus = zrodlo.element.xml
    for nazwa, wzorzec in (("przypisy", "footnoteReference"), ("pola (spis treści, numery)", "w:instrText"),
                           ("pola formularza", "w:sdt>"), ("komentarze", "commentReference")):
        if wzorzec in korpus:
            uwagi.append(nazwa)
    niepuste = 0
    style_celu = {s.name for s in Document(argumenty[1]).styles} if len(argumenty) > 1 else set()
    akapity_zrodla = list(elementy(zrodlo))
    klasy = {}
    for indeks, element in enumerate(akapity_zrodla):
        if isinstance(element, Paragraph):
            if element.text.strip():
                niepuste += 1
            klasy[indeks] = klasyfikuj(zrodlo, element, rozmiar_tekstu, niepuste if element.text.strip() else 0,
                                       style_celu)
    rozmiary_naglowkow = sorted({float(k[9:]) for k in klasy.values() if k.startswith("naglowek?")}, reverse=True)
    for indeks, klasa in klasy.items():
        if klasa.startswith("naglowek?"):
            klasy[indeks] = "naglowek" + str(min(rozmiary_naglowkow.index(float(klasa[9:])) + 1, 3))
    for indeks, element in enumerate(akapity_zrodla):
        numer = indeks + 1
        if isinstance(element, Table):
            zliczone["tabela"] = zliczone.get("tabela", 0) + 1
            if plan:
                print(f"{numer:3d} [tabela] {len(element.rows)} x {len(element.columns)}")
            else:
                przelej_tabele(element, cel, styl)
            continue
        klasa = klasy[indeks]
        zliczone[klasa] = zliczone.get(klasa, 0) + 1
        if plan:
            print(f"{numer:3d} [{klasa}] {element.text.strip()[:70]}")
            continue
        if klasa == "pusty":
            continue
        if klasa == "obraz":
            if not dodaj_obraz(zrodlo, element, cel, styl):
                uwagi.append("obrazy zakotwiczone (poza tekstem)")
            continue
        nazwa_stylu = klasa[5:] if klasa.startswith("styl:") else styl[klasa]
        akapit = cel.add_paragraph(style=cel.styles[nazwa_stylu])
        usun = None if klasa.startswith("styl:") else PUNKTOR if klasa in ("lista", "lista2") else NUMER if klasa == "numerowana" else (
            NUMER_NAGLOWKA if klasa.startswith("naglowek") else None)
        kopiuj_przebiegi(element, akapit, usun if not numeracja_rodzaj(zrodlo, element) else None)
    print("klasyfikacja:", ", ".join(f"{k} {v}" for k, v in sorted(zliczone.items())))
    for nazwa in dict.fromkeys(uwagi):
        print(f"UWAGA: źródło ma {nazwa}; nie zostały przeniesione")
    if not plan:
        tytul = (opcje.get("--stopka") or zrodlo.core_properties.title
                 or next((e.text.strip() for i, e in enumerate(akapity_zrodla)
                          if klasy.get(i) == "tytul"), ""))
        akapit_stopki = cel.sections[0].footer.paragraphs[0] if cel.sections[0].footer.paragraphs else None
        if tytul and akapit_stopki is not None and akapit_stopki.runs and "\tStrona" in akapit_stopki.runs[0].text:
            akapit_stopki.runs[0].text = f"{tytul}\tStrona "
        cel.core_properties.title = tytul or cel.core_properties.title
        cel.save(argumenty[2])
        print(f"zapisano {argumenty[2]}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/przelej-do-szablonu.py`
