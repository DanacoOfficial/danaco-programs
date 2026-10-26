#!/usr/bin/env python3
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/buduj-szablony.py
#
# Buduje wzorce dokumentów z prawdziwymi stylami (nie formatowaniem ręcznym): raport, pismo, umowa (DOCX),
# zestawienie (XLSX) i prezentacja (PPTX). Wzorce trafiają do assets/ i są punktem wyjścia: kopiujesz plik,
# podmieniasz treść w istniejących stylach i nie dodajesz nowych.
# Uruchamianie: python-dokumenty-2 buduj-szablony.py KATALOG_WYNIKOW [raport|pismo|umowa|zestawienie|prezentacja]…
# Identyfikacja klienta: zmienne SZABLON_AKCENT, SZABLON_ATRAMENT, SZABLON_TEKST, SZABLON_PRZYGASZONY, SZABLON_TLO,
# SZABLON_KRESKA, SZABLON_SERIA_TLA (kolory HEX bez #), SZABLON_KROJ_TEKSTU, SZABLON_KROJ_NAGLOWKOW podmieniają paletę i krój.
import os
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Mm, Pt, RGBColor

ATRAMENT = os.environ.get("SZABLON_ATRAMENT", "17283B")
TEKST = os.environ.get("SZABLON_TEKST", "222B36")
PRZYGASZONY = os.environ.get("SZABLON_PRZYGASZONY", "5B6770")
AKCENT = os.environ.get("SZABLON_AKCENT", "0E5A6B")
KRESKA = os.environ.get("SZABLON_KRESKA", "CBD3D9")
SERIA_TLA = os.environ.get("SZABLON_SERIA_TLA", "7A949E")
TLO = os.environ.get("SZABLON_TLO", "EEF3F5")
KROJ_TEKSTU = os.environ.get("SZABLON_KROJ_TEKSTU", "Cambria")
KROJ_NAGLOWKOW = os.environ.get("SZABLON_KROJ_NAGLOWKOW", "Calibri")
ZAMIANA_ZNAKOW = dict(zip("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ"))


def rgb(hex6):
    return RGBColor.from_string(hex6)


def oczysc_motyw_kroju(styl):
    krojow = styl.element.xpath("./w:rPr/w:rFonts")
    for el in krojow:
        for atrybut in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            el.attrib.pop(qn("w:" + atrybut), None)
    kolory = styl.element.xpath("./w:rPr/w:color")
    for el in kolory:
        for atrybut in ("themeColor", "themeShade", "themeTint"):
            el.attrib.pop(qn("w:" + atrybut), None)


def ustaw_styl(doc, nazwa, kroj=None, rozmiar=None, kolor=None, pogrubienie=None, kursywa=None,
               przed=None, po=None, interlinia=None, wyrownanie=None, nastepny=None, razem_z_nastepnym=None,
               bazowy=None, rodzaj=WD_STYLE_TYPE.PARAGRAPH, wciecie_lewe=None, wciecie_pierwsze=None):
    try:
        styl = doc.styles[nazwa]
    except KeyError:
        styl = doc.styles.add_style(nazwa, rodzaj)
        styl.element.set(qn("w:styleId"), "".join(ZAMIANA_ZNAKOW.get(z, z) for z in nazwa if z != " "))
        styl.base_style = doc.styles[bazowy or "Normal"]
    oczysc_motyw_kroju(styl)
    for sciezka in ("./w:pPr/w:pBdr", "./w:pPr/w:tabs", "./w:rPr/w:spacing", "./w:rPr/w:kern"):
        for el in styl.element.xpath(sciezka):
            el.getparent().remove(el)
    if kroj:
        styl.font.name = kroj
        rfonts = styl.element.get_or_add_rPr().get_or_add_rFonts()
        for atrybut in ("w:eastAsia", "w:cs"):
            rfonts.set(qn(atrybut), kroj)
    if rozmiar:
        styl.font.size = Pt(rozmiar)
    if kolor:
        styl.font.color.rgb = rgb(kolor)
    if pogrubienie is not None:
        styl.font.bold = pogrubienie
    if kursywa is not None:
        styl.font.italic = kursywa
    akapit = styl.paragraph_format
    if przed is not None:
        akapit.space_before = Pt(przed)
    if po is not None:
        akapit.space_after = Pt(po)
    if interlinia is not None:
        akapit.line_spacing = interlinia
    if wyrownanie is not None:
        akapit.alignment = wyrownanie
    if razem_z_nastepnym is not None:
        akapit.keep_with_next = razem_z_nastepnym
    if wciecie_lewe is not None:
        akapit.left_indent = Mm(wciecie_lewe)
    if wciecie_pierwsze is not None:
        akapit.first_line_indent = Mm(wciecie_pierwsze)
    if nastepny:
        styl.next_paragraph_style = doc.styles[nastepny]
    return styl


def obramowanie_akapitu(styl, strony):
    ppr = styl.element.get_or_add_pPr()
    for el in ppr.findall(qn("w:pBdr")):
        ppr.remove(el)
    ramka = OxmlElement("w:pBdr")
    for strona, (grubosc, kolor, odstep) in strony.items():
        el = OxmlElement("w:" + strona)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(grubosc))
        el.set(qn("w:space"), str(odstep))
        el.set(qn("w:color"), kolor)
        ramka.append(el)
    kolejnosc = ("w:pStyle", "w:keepNext", "w:keepLines", "w:pageBreakBefore", "w:widowControl", "w:numPr")
    miejsce = None
    for znacznik in kolejnosc:
        for el in ppr.findall(qn(znacznik)):
            miejsce = el
    if miejsce is not None:
        miejsce.addnext(ramka)
    else:
        ppr.insert(0, ramka)


def tlo_akapitu(styl, kolor):
    ppr = styl.element.get_or_add_pPr()
    cien = OxmlElement("w:shd")
    cien.set(qn("w:val"), "clear")
    cien.set(qn("w:color"), "auto")
    cien.set(qn("w:fill"), kolor)
    ppr.append(cien)


def przygotuj_dokument(margines_lewy=25, margines_prawy=25, gora=25, dol=22, interlinia=1.3):
    doc = Document()
    sekcja = doc.sections[0]
    sekcja.page_width, sekcja.page_height = Mm(210), Mm(297)
    sekcja.left_margin, sekcja.right_margin = Mm(margines_lewy), Mm(margines_prawy)
    sekcja.top_margin, sekcja.bottom_margin = Mm(gora), Mm(dol)
    sekcja.header_distance, sekcja.footer_distance = Mm(12), Mm(11)
    wlasciwosci = doc.core_properties
    wlasciwosci.language = "pl-PL"
    ustaw_styl(doc, "Normal", KROJ_TEKSTU, 11, TEKST, przed=0, po=6, interlinia=interlinia)
    rpr = doc.styles["Normal"].element.get_or_add_rPr()
    jezyk = OxmlElement("w:lang")
    jezyk.set(qn("w:val"), "pl-PL")
    jezyk.set(qn("w:eastAsia"), "pl-PL")
    rpr.append(jezyk)
    return doc


def wlacz_dzielenie_wyrazow(doc):
    ustawienia = doc.settings.element
    dzielenie = OxmlElement("w:autoHyphenation")
    limit = OxmlElement("w:consecutiveHyphenLimit")
    limit.set(qn("w:val"), "2")
    strefa = OxmlElement("w:hyphenationZone")
    strefa.set(qn("w:val"), "425")
    tabulacja = ustawienia.find(qn("w:defaultTabStop"))
    if tabulacja is not None:
        tabulacja.addnext(dzielenie)
    else:
        ustawienia.insert(0, dzielenie)
    dzielenie.addnext(limit)
    limit.addnext(strefa)


def styl_naglowkow(doc, h1=17, h2=13.5, h3=11.5):
    ustaw_styl(doc, "Heading 1", KROJ_NAGLOWKOW, h1, ATRAMENT, True, False, 22, 8, 1.05, nastepny="Normal",
               razem_z_nastepnym=True)
    ustaw_styl(doc, "Heading 2", KROJ_NAGLOWKOW, h2, ATRAMENT, True, False, 16, 5, 1.05, nastepny="Normal",
               razem_z_nastepnym=True)
    ustaw_styl(doc, "Heading 3", KROJ_NAGLOWKOW, h3, AKCENT, True, False, 12, 3, 1.05, nastepny="Normal",
               razem_z_nastepnym=True)


def dodaj_numeracje(doc, abstrakt_xml, id_abstrakt, id_num):
    numeracja = doc.part.numbering_part.element
    abstrakt = parse_xml(abstrakt_xml.replace("{ns}", nsdecls("w")).replace("{id}", str(id_abstrakt)))
    pierwszy_num = numeracja.find(qn("w:num"))
    if pierwszy_num is not None:
        pierwszy_num.addprevious(abstrakt)
    else:
        numeracja.append(abstrakt)
    num = parse_xml(
        f'<w:num {nsdecls("w")} w:numId="{id_num}"><w:abstractNumId w:val="{id_abstrakt}"/></w:num>')
    numeracja.append(num)
    return id_num


def poziom(ilvl, format_liczby, tekst, lewy_twips, wiszace_twips, styl=None, krój=None, rozmiar=None, wyr="left",
           kolor=None, pogrubienie=False, po_numerze="tab"):
    pstyle = f'<w:pStyle w:val="{styl}"/>' if styl else ""
    rpr = ""
    if krój or rozmiar or kolor or pogrubienie:
        rpr = "<w:rPr>"
        if krój:
            rpr += f'<w:rFonts w:ascii="{krój}" w:hAnsi="{krój}" w:cs="{krój}"/>'
        if pogrubienie:
            rpr += "<w:b/>"
        if kolor:
            rpr += f'<w:color w:val="{kolor}"/>'
        if rozmiar:
            rpr += f'<w:sz w:val="{int(rozmiar * 2)}"/>'
        rpr += "</w:rPr>"
    return (f'<w:lvl w:ilvl="{ilvl}"><w:start w:val="1"/><w:numFmt w:val="{format_liczby}"/>{pstyle}'
            f'<w:suff w:val="{po_numerze}"/><w:lvlText w:val="{tekst}"/><w:lvlJc w:val="{wyr}"/>'
            f'<w:pPr><w:ind w:left="{lewy_twips}" w:hanging="{wiszace_twips}"/></w:pPr>{rpr}</w:lvl>')


def powiaz_styl_z_lista(styl, id_num, poziom_listy):
    ppr = styl.element.get_or_add_pPr()
    for el in ppr.findall(qn("w:numPr")):
        ppr.remove(el)
    numpr = parse_xml(
        f'<w:numPr {nsdecls("w")}><w:ilvl w:val="{poziom_listy}"/><w:numId w:val="{id_num}"/></w:numPr>')
    miejsce = None
    for znacznik in ("w:pStyle", "w:keepNext", "w:keepLines", "w:pageBreakBefore", "w:widowControl"):
        for el in ppr.findall(qn(znacznik)):
            miejsce = el
    if miejsce is not None:
        miejsce.addnext(numpr)
    else:
        ppr.insert(0, numpr)


def numeracja_naglowkow(doc):
    poziomy = "".join([
        poziom(0, "decimal", "%1.", 567, 567, "Heading1"),
        poziom(1, "decimal", "%1.%2", 567, 567, "Heading2"),
        poziom(2, "decimal", "%1.%2.%3", 709, 709, "Heading3"),
    ])
    abstrakt = ('<w:abstractNum {ns} w:abstractNumId="{id}"><w:multiLevelType w:val="multilevel"/>'
                + poziomy + "</w:abstractNum>")
    id_num = dodaj_numeracje(doc, abstrakt, 90, 90)
    for i, nazwa in enumerate(("Heading 1", "Heading 2", "Heading 3")):
        powiaz_styl_z_lista(doc.styles[nazwa], id_num, i)


def listy_punktowane(doc):
    punkty = "".join([
        poziom(0, "bullet", "•", 397, 284, "ListBullet", "Calibri", None, "left", AKCENT),
        poziom(1, "bullet", "–", 794, 284, "ListBullet2", "Calibri", None, "left", PRZYGASZONY),
    ])
    abstrakt_p = ('<w:abstractNum {ns} w:abstractNumId="{id}"><w:multiLevelType w:val="hybridMultilevel"/>'
                  + punkty + "</w:abstractNum>")
    id_p = dodaj_numeracje(doc, abstrakt_p, 91, 91)
    liczby = "".join([
        poziom(0, "decimal", "%1.", 397, 340, "ListNumber", "Calibri", None, "left", AKCENT, True),
        poziom(1, "lowerLetter", "%2)", 794, 340, "ListNumber2", "Calibri", None, "left", PRZYGASZONY),
    ])
    abstrakt_n = ('<w:abstractNum {ns} w:abstractNumId="{id}"><w:multiLevelType w:val="hybridMultilevel"/>'
                  + liczby + "</w:abstractNum>")
    id_n = dodaj_numeracje(doc, abstrakt_n, 92, 92)
    for nazwa, id_num, poz in (("List Bullet", id_p, 0), ("List Bullet 2", id_p, 1),
                               ("List Number", id_n, 0), ("List Number 2", id_n, 1)):
        styl = doc.styles[nazwa]
        oczysc_motyw_kroju(styl)
        powiaz_styl_z_lista(styl, id_num, poz)
        styl.paragraph_format.space_after = Pt(3)
        styl.paragraph_format.left_indent = None
        styl.paragraph_format.first_line_indent = None


def styl_tabeli(doc):
    xml = f'''<w:style {nsdecls("w")} w:type="table" w:customStyle="1" w:styleId="TabelaDane">
<w:name w:val="Tabela dane"/><w:basedOn w:val="TableNormal"/><w:uiPriority w:val="59"/><w:qFormat/>
<w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>
<w:tblPr><w:tblStyleRowBandSize w:val="1"/><w:tblBorders>
<w:top w:val="single" w:sz="8" w:space="0" w:color="{AKCENT}"/>
<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{AKCENT}"/>
<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{KRESKA}"/></w:tblBorders>
<w:tblCellMar><w:top w:w="70" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>
<w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr>
<w:tblStylePr w:type="firstRow"><w:rPr><w:b/><w:color w:val="{ATRAMENT}"/></w:rPr><w:tcPr>
<w:tcBorders><w:bottom w:val="single" w:sz="8" w:space="0" w:color="{AKCENT}"/></w:tcBorders>
<w:shd w:val="clear" w:color="auto" w:fill="{TLO}"/></w:tcPr></w:tblStylePr>
<w:tblStylePr w:type="lastRow"><w:rPr><w:b/></w:rPr><w:tcPr><w:tcBorders>
<w:top w:val="single" w:sz="8" w:space="0" w:color="{AKCENT}"/></w:tcBorders></w:tcPr></w:tblStylePr>
</w:style>'''
    doc.styles.element.append(parse_xml(xml))
    ustaw_styl(doc, "Tabela tekst", KROJ_NAGLOWKOW, 9.5, TEKST, po=0, interlinia=1.1)
    ustaw_styl(doc, "Tabela liczba", KROJ_NAGLOWKOW, 9.5, TEKST, po=0, interlinia=1.1,
               wyrownanie=WD_ALIGN_PARAGRAPH.RIGHT, bazowy="Tabela tekst")


def style_pomocnicze(doc):
    ustaw_styl(doc, "Caption", KROJ_NAGLOWKOW, 9, PRZYGASZONY, False, False, 4, 10, 1.1, razem_z_nastepnym=False)
    ustaw_styl(doc, "Podpis tabeli", KROJ_NAGLOWKOW, 9, PRZYGASZONY, True, False, 10, 4, 1.1,
               razem_z_nastepnym=True, bazowy="Caption")
    ustaw_styl(doc, "Wyróżnienie", KROJ_NAGLOWKOW, 11, ATRAMENT, interlinia=1.25, przed=8, po=10,
               wciecie_lewe=4)
    obramowanie_akapitu(doc.styles["Wyróżnienie"], {"left": (24, AKCENT, 10)})
    tlo_akapitu(doc.styles["Wyróżnienie"], TLO)
    ustaw_styl(doc, "Header", KROJ_NAGLOWKOW, 8.5, PRZYGASZONY, po=0, interlinia=1.0)
    ustaw_styl(doc, "Footer", KROJ_NAGLOWKOW, 8.5, PRZYGASZONY, po=0, interlinia=1.0)


def pole(akapit, instrukcja, tekst_zastepczy="1"):
    for typ in ("begin", None, "separate", "tekst", "end"):
        przebieg = akapit.add_run()
        if typ == "tekst":
            przebieg.text = tekst_zastepczy
            continue
        if typ is None:
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = f" {instrukcja} "
            przebieg._r.append(instr)
            continue
        znak = OxmlElement("w:fldChar")
        znak.set(qn("w:fldCharType"), typ)
        przebieg._r.append(znak)


def stopka_ze_stronami(doc, lewy_tekst):
    sekcja = doc.sections[0]
    stopka = sekcja.footer.paragraphs[0]
    stopka.style = doc.styles["Footer"]
    szerokosc = sekcja.page_width - sekcja.left_margin - sekcja.right_margin
    stopka.paragraph_format.tab_stops.add_tab_stop(szerokosc, WD_TAB_ALIGNMENT.RIGHT)
    obramowanie = OxmlElement("w:pBdr")
    gora = OxmlElement("w:top")
    for k, v in (("val", "single"), ("sz", "4"), ("space", "6"), ("color", KRESKA)):
        gora.set(qn("w:" + k), v)
    obramowanie.append(gora)
    stopka._p.get_or_add_pPr().append(obramowanie)
    stopka.add_run(lewy_tekst + "\tStrona ")
    pole(stopka, "PAGE")
    stopka.add_run(" z ")
    pole(stopka, "NUMPAGES")


def tabela(doc, naglowki, wiersze, szerokosci_mm, liczby_w_kolumnach=(), wiersz_sumy=False):
    tab = doc.add_table(rows=1, cols=len(naglowki))
    tab.style = doc.styles["Tabela dane"]
    tab.alignment = WD_TABLE_ALIGNMENT.LEFT
    tab.autofit = False
    tblpr = tab._tbl.tblPr
    look = tblpr.find(qn("w:tblLook"))
    if look is None:
        look = OxmlElement("w:tblLook")
        tblpr.append(look)
    look.set(qn("w:val"), "0460" if wiersz_sumy else "0420")
    look.set(qn("w:firstRow"), "1")
    look.set(qn("w:lastRow"), "1" if wiersz_sumy else "0")
    look.set(qn("w:noHBand"), "1")
    look.set(qn("w:noVBand"), "1")
    wiersz_naglowka = tab.rows[0]
    trpr = wiersz_naglowka._tr.get_or_add_trPr()
    trpr.append(OxmlElement("w:tblHeader"))
    for i, tekst in enumerate(naglowki):
        komorka = wiersz_naglowka.cells[i]
        akapit = komorka.paragraphs[0]
        akapit.style = doc.styles["Tabela liczba" if i in liczby_w_kolumnach else "Tabela tekst"]
        akapit.add_run(tekst)
    for dane in wiersze:
        komorki = tab.add_row().cells
        for i, tekst in enumerate(dane):
            akapit = komorki[i].paragraphs[0]
            akapit.style = doc.styles["Tabela liczba" if i in liczby_w_kolumnach else "Tabela tekst"]
            akapit.add_run(tekst)
    for wiersz in tab.rows:
        wiersz._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i, komorka in enumerate(wiersz.cells):
            komorka.width = Mm(szerokosci_mm[i])
    return tab


def wykres_slupkowy(sciezka, dane, etykiety, szerokosc_px=1500, wysokosc_px=620):
    from PIL import Image, ImageDraw, ImageFont
    skala = 3
    w, h = szerokosc_px, wysokosc_px
    obraz = Image.new("RGB", (w * skala, h * skala), "white")
    rysunek = ImageDraw.Draw(obraz)
    krój = "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf"
    if not Path(krój).exists():
        raise FileNotFoundError(krój)
    czcionka = ImageFont.truetype(krój, 28 * skala)
    wartosci = ImageFont.truetype(krój, 32 * skala)
    lewy, prawy, gora, dol = 90 * skala, 20 * skala, 50 * skala, 80 * skala
    maks = 60
    wys_wykresu = h * skala - gora - dol
    for krok in range(0, maks + 1, 20):
        y = gora + wys_wykresu - wys_wykresu * krok / maks
        rysunek.line([(lewy, y), (w * skala - prawy, y)], fill="#" + KRESKA, width=skala)
        rysunek.text((lewy - 16 * skala, y), str(krok), font=czcionka, fill="#" + PRZYGASZONY, anchor="rm")
    szer_pola = (w * skala - lewy - prawy) / len(dane)
    for i, (wartosc, etykieta) in enumerate(zip(dane, etykiety)):
        x0 = lewy + i * szer_pola + szer_pola * 0.22
        x1 = lewy + (i + 1) * szer_pola - szer_pola * 0.22
        y0 = gora + wys_wykresu - wys_wykresu * wartosc / maks
        ostatni = i == len(dane) - 1
        rysunek.rectangle([x0, y0, x1, gora + wys_wykresu], fill="#" + (AKCENT if ostatni else SERIA_TLA))
        rysunek.text(((x0 + x1) / 2, y0 - 10 * skala), f"{wartosc}".replace(".", ","), font=wartosci,
                     fill="#" + ATRAMENT, anchor="ms")
        rysunek.text(((x0 + x1) / 2, h * skala - dol + 42 * skala), etykieta, font=czcionka,
                     fill="#" + PRZYGASZONY, anchor="mm")
    obraz = obraz.resize((w, h), Image.LANCZOS)
    obraz.save(sciezka, dpi=(200, 200))


def raport(wynik):
    doc = przygotuj_dokument(margines_lewy=27, margines_prawy=27)
    styl_naglowkow(doc)
    ustaw_styl(doc, "Title", KROJ_NAGLOWKOW, 30, ATRAMENT, True, False, 0, 6, 1.0)
    ustaw_styl(doc, "Subtitle", KROJ_NAGLOWKOW, 13, PRZYGASZONY, False, False, 0, 14, 1.15)
    obramowanie_akapitu(doc.styles["Subtitle"], {"bottom": (12, AKCENT, 14)})
    ustaw_styl(doc, "Metadane", KROJ_NAGLOWKOW, 9, PRZYGASZONY, po=22, interlinia=1.2)
    ustaw_styl(doc, "Nagłówek bez numeru", KROJ_NAGLOWKOW, 13, ATRAMENT, True, False, 6, 8, 1.05,
               razem_z_nastepnym=True, nastepny="Normal")
    ustaw_styl(doc, "TOC Heading", KROJ_NAGLOWKOW, 13, ATRAMENT, True, False, 6, 8, 1.05)
    doc.styles["TOC Heading"].base_style = doc.styles["Normal"]
    for sciezka in ("./w:pPr/w:outlineLvl", "./w:pPr/w:numPr"):
        for el in doc.styles["TOC Heading"].element.xpath(sciezka):
            el.getparent().remove(el)
    for nazwa, wciecie in (("TOC 1", 0), ("TOC 2", 6)):
        ustaw_styl(doc, nazwa, KROJ_NAGLOWKOW, 10.5, TEKST, nazwa == "TOC 1", False, 3, 2, 1.1,
                   wciecie_lewe=wciecie)
        doc.styles[nazwa].element.set(qn("w:styleId"), nazwa.replace(" ", ""))
    numeracja_naglowkow(doc)
    listy_punktowane(doc)
    styl_tabeli(doc)
    style_pomocnicze(doc)
    stopka_ze_stronami(doc, "Raport kwartalny · III kwartał 2026")
    doc.add_paragraph("Raport kwartalny", style="Title")
    doc.add_paragraph("Sprzedaż i realizacja zamówień w III kwartale 2026 roku", style="Subtitle")
    doc.add_paragraph("Dział Sprzedaży · 12 października 2026 · wersja do akceptacji", style="Metadane")
    doc.add_paragraph("Najważniejsze wnioski", style="Nagłówek bez numeru")
    doc.add_paragraph(
        "Sprzedaż w III kwartale wyniosła 48,2 mln zł i była o 12% wyższa niż w poprzednim kwartale. "
        "Wzrost zapewniły zamówienia stałych klientów; udział nowych klientów spadł do 9%.", style="Wyróżnienie")
    doc.add_paragraph("Wprowadzenie", style="Heading 1")
    doc.add_paragraph(
        "Raport opisuje wyniki sprzedaży w trzecim kwartale 2026 roku oraz stan realizacji zamówień na dzień "
        "30 września. Dane pochodzą z systemu zamówień i zostały uzgodnione z księgowością. Wartości podano "
        "w złotych netto, o ile nie zaznaczono inaczej.")
    doc.add_paragraph("Wyniki sprzedaży", style="Heading 1")
    doc.add_paragraph("Sprzedaż według kwartałów", style="Heading 2")
    doc.add_paragraph(
        "Po spadku w pierwszym kwartale sprzedaż rośnie od trzech kwartałów z rzędu. Najsilniej wzrosły "
        "zamówienia na usługi serwisowe, które stanowią obecnie 41% przychodów.")
    sciezka_obrazu = Path(wynik) / "_wykres.png"
    wykres_slupkowy(sciezka_obrazu, [31.4, 35.9, 43.0, 48.2], ["I kw. 2025", "IV kw. 2025", "II kw. 2026", "III kw. 2026"])
    akapit_obrazu = doc.add_paragraph()
    akapit_obrazu.paragraph_format.keep_with_next = True
    akapit_obrazu.paragraph_format.space_before = Pt(6)
    akapit_obrazu.add_run().add_picture(str(sciezka_obrazu), width=Mm(160))
    opis_obrazu = akapit_obrazu._p.xpath(".//wp:docPr")[0]
    opis_obrazu.set("descr", "Wykres słupkowy: sprzedaż rośnie z 31,4 mln zł w I kwartale 2025 do 48,2 mln zł "
                             "w III kwartale 2026.")
    opis_obrazu.set("title", "Sprzedaż według kwartałów")
    legenda = doc.add_paragraph(style="Caption")
    legenda.add_run("Rysunek ")
    pole(legenda, "SEQ Rysunek \\* ARABIC")
    legenda.add_run(". Sprzedaż netto w mln zł; ostatni kwartał wyróżniono kolorem.")
    doc.add_paragraph("Struktura przychodów", style="Heading 2")
    doc.add_paragraph(
        "Tabela 1 pokazuje podział przychodów na linie produktowe. Usługi serwisowe zastąpiły sprzedaż "
        "urządzeń jako największe źródło przychodów.")
    podpis = doc.add_paragraph(style="Podpis tabeli")
    podpis.add_run("Tabela ")
    pole(podpis, "SEQ Tabela \\* ARABIC")
    podpis.add_run(". Przychody według linii produktowych, III kwartał 2026")
    tabela(doc, ["Linia produktowa", "Przychód (mln zł)", "Udział", "Zmiana kw./kw."],
           [["Usługi serwisowe", "19,8", "41%", "+18%"], ["Urządzenia", "16,3", "34%", "+4%"],
            ["Części zamienne", "8,1", "17%", "+9%"], ["Szkolenia", "4,0", "8%", "+22%"]],
           [62, 38, 28, 32], liczby_w_kolumnach=(1, 2, 3))
    doc.add_paragraph("Realizacja zamówień", style="Heading 1")
    doc.add_paragraph("Na koniec kwartału otwartych było 214 zamówień. Główne przyczyny opóźnień:")
    doc.add_paragraph("brak części od dwóch dostawców, co dotyczyło 37 zamówień;", style="List Bullet")
    doc.add_paragraph("zmiany zakresu zgłoszone przez klientów po potwierdzeniu zamówienia;", style="List Bullet")
    doc.add_paragraph("wydłużony czas odbioru technicznego u największych odbiorców.", style="List Bullet")
    doc.add_paragraph("Rekomendacje", style="Heading 1")
    doc.add_paragraph("Zarząd powinien rozstrzygnąć trzy sprawy przed rozpoczęciem planowania czwartego kwartału:")
    doc.add_paragraph("zatwierdzić drugiego dostawcę kluczowych części;", style="List Number")
    doc.add_paragraph("ustalić okno zmian zakresu zamówienia, po którym zmiana oznacza nowe zamówienie;",
                      style="List Number")
    doc.add_paragraph("przydzielić budżet na pozyskanie nowych klientów, których udział spadł.", style="List Number")
    sciezka_obrazu.unlink()
    doc.core_properties.title = "Raport kwartalny: sprzedaż i realizacja zamówień, III kwartał 2026"
    doc.save(Path(wynik) / "szablon-raport.docx")


def pismo(wynik):
    doc = przygotuj_dokument(margines_lewy=30, margines_prawy=35, gora=22, dol=20, interlinia=1.25)
    ustaw_styl(doc, "Nadawca", KROJ_NAGLOWKOW, 9.5, PRZYGASZONY, po=0, interlinia=1.2, bazowy="Normal")
    ustaw_styl(doc, "Dane nadawcy", KROJ_NAGLOWKOW, 9.5, PRZYGASZONY, po=0, interlinia=1.2, bazowy="Nadawca",
               wciecie_lewe=3)
    obramowanie_akapitu(doc.styles["Dane nadawcy"], {"left": (18, AKCENT, 8)})
    ustaw_styl(doc, "Miejscowość i data", KROJ_NAGLOWKOW, 10.5, TEKST, po=28, interlinia=1.2, bazowy="Normal",
               wyrownanie=WD_ALIGN_PARAGRAPH.RIGHT)
    ustaw_styl(doc, "Adresat", KROJ_TEKSTU, 11, TEKST, po=0, interlinia=1.25, bazowy="Normal", wciecie_lewe=75)
    ustaw_styl(doc, "Temat pisma", KROJ_NAGLOWKOW, 11.5, ATRAMENT, True, False, 26, 12, 1.15, bazowy="Normal",
               razem_z_nastepnym=True)
    ustaw_styl(doc, "Treść pisma", KROJ_TEKSTU, 11, TEKST, po=8, interlinia=1.35, bazowy="Normal",
               wyrownanie=WD_ALIGN_PARAGRAPH.LEFT)
    ustaw_styl(doc, "Podpis", KROJ_TEKSTU, 11, TEKST, po=0, interlinia=1.2, bazowy="Normal", wciecie_lewe=75,
               razem_z_nastepnym=True)
    ustaw_styl(doc, "Header", KROJ_NAGLOWKOW, 8.5, PRZYGASZONY, po=0, interlinia=1.0)
    ustaw_styl(doc, "Footer", KROJ_NAGLOWKOW, 8, PRZYGASZONY, po=0, interlinia=1.15)
    doc.add_paragraph("Biuro Obsługi Klienta", style="Dane nadawcy").runs[0].bold = True
    for wiersz in ("ul. Piotrkowska 120, 90-006 Łódź", "tel. 42 555 01 20 · biuro@example.pl"):
        doc.add_paragraph(wiersz, style="Dane nadawcy")
    miejsce = doc.add_paragraph("Łódź, 12 października 2026 r.", style="Miejscowość i data")
    miejsce.paragraph_format.space_before = Pt(14)
    doc.add_paragraph("Pani Katarzyna Nowak", style="Adresat")
    doc.add_paragraph("Dyrektor Zakupów", style="Adresat")
    doc.add_paragraph("Przykładowa Spółka z o.o.", style="Adresat")
    doc.add_paragraph("ul. Długa 15", style="Adresat")
    doc.add_paragraph("00-238 Warszawa", style="Adresat")
    doc.add_paragraph("Dotyczy: oferty nr 118/2026 na dostawę i montaż systemu rejestracji", style="Temat pisma")
    doc.add_paragraph("Szanowna Pani Dyrektor,", style="Treść pisma")
    doc.add_paragraph(
        "w odpowiedzi na zapytanie z 3 października przedstawiamy ofertę na dostawę i montaż systemu "
        "rejestracji zamówień. Cena obejmuje urządzenia, instalację w trzech lokalizacjach oraz szkolenie "
        "dla 24 pracowników.", style="Treść pisma")
    doc.add_paragraph(
        "Montaż możemy rozpocząć 9 listopada, a odbiór końcowy zaplanować na 4 grudnia. Oferta jest "
        "ważna do 30 października 2026 r. Szczegóły techniczne i harmonogram znajdują się w załączniku.",
        style="Treść pisma")
    doc.add_paragraph("Chętnie przedstawimy rozwiązanie na spotkaniu w Państwa siedzibie.", style="Treść pisma")
    zwrot = doc.add_paragraph("Z poważaniem", style="Podpis")
    zwrot.paragraph_format.space_before = Pt(18)
    zwrot.paragraph_format.space_after = Pt(34)
    doc.add_paragraph("Marek Wiśniewski", style="Podpis").runs[0].bold = True
    doc.add_paragraph("Kierownik Biura Obsługi Klienta", style="Podpis")
    zal = doc.add_paragraph("Załącznik: harmonogram i specyfikacja techniczna (4 strony)", style="Nadawca")
    zal.paragraph_format.space_before = Pt(26)
    stopka = doc.sections[0].footer.paragraphs[0]
    stopka.style = doc.styles["Footer"]
    stopka.add_run("Przykładowa Spółka z o.o. · KRS 0000123456 · NIP 725-000-00-00 · kapitał zakładowy 50 000 zł")
    doc.core_properties.title = "Oferta nr 118/2026 na dostawę i montaż systemu rejestracji"
    doc.save(Path(wynik) / "szablon-pismo.docx")


def umowa(wynik):
    doc = przygotuj_dokument(margines_lewy=25, margines_prawy=25, gora=25, dol=22, interlinia=1.3)
    ustaw_styl(doc, "Title", KROJ_NAGLOWKOW, 18, ATRAMENT, True, False, 0, 4, 1.05, wyrownanie=WD_ALIGN_PARAGRAPH.CENTER)
    ustaw_styl(doc, "Subtitle", KROJ_TEKSTU, 10.5, PRZYGASZONY, False, False, 0, 16, 1.2,
               wyrownanie=WD_ALIGN_PARAGRAPH.CENTER)
    ustaw_styl(doc, "Strony umowy", KROJ_TEKSTU, 11, TEKST, po=6, interlinia=1.3, bazowy="Normal",
               wyrownanie=WD_ALIGN_PARAGRAPH.JUSTIFY)
    ustaw_styl(doc, "Paragraf umowy", KROJ_NAGLOWKOW, 11, ATRAMENT, True, False, 16, 6, 1.1, bazowy="Normal",
               wyrownanie=WD_ALIGN_PARAGRAPH.CENTER, razem_z_nastepnym=True)
    ustaw_styl(doc, "Ustęp umowy", KROJ_TEKSTU, 11, TEKST, po=5, interlinia=1.3, bazowy="Normal",
               wyrownanie=WD_ALIGN_PARAGRAPH.JUSTIFY)
    ustaw_styl(doc, "Punkt umowy", KROJ_TEKSTU, 11, TEKST, po=3, interlinia=1.3, bazowy="Normal",
               wyrownanie=WD_ALIGN_PARAGRAPH.JUSTIFY)
    ustaw_styl(doc, "Litera umowy", KROJ_TEKSTU, 11, TEKST, po=2, interlinia=1.3, bazowy="Normal",
               wyrownanie=WD_ALIGN_PARAGRAPH.JUSTIFY)
    poziomy = "".join([
        poziom(0, "decimal", "§ %1.", 0, 0, "ParagrafUmowy", KROJ_NAGLOWKOW, None, "left", ATRAMENT, True,
               "space"),
        poziom(1, "decimal", "%2.", 425, 425, "UstepUmowy"),
        poziom(2, "decimal", "%3)", 851, 426, "PunktUmowy"),
        poziom(3, "lowerLetter", "%4)", 1276, 425, "LiteraUmowy"),
    ])
    abstrakt = ('<w:abstractNum {ns} w:abstractNumId="{id}"><w:multiLevelType w:val="multilevel"/>'
                + poziomy + "</w:abstractNum>")
    id_num = dodaj_numeracje(doc, abstrakt, 93, 93)
    for nazwa, p in (("Paragraf umowy", 0), ("Ustęp umowy", 1), ("Punkt umowy", 2), ("Litera umowy", 3)):
        powiaz_styl_z_lista(doc.styles[nazwa], id_num, p)
    style_pomocnicze(doc)
    wlacz_dzielenie_wyrazow(doc)
    ppr_stron = doc.styles["Strony umowy"].element.get_or_add_pPr()
    zakaz = OxmlElement("w:suppressAutoHyphens")
    nastepny = next((el for el in ppr_stron if el.tag in (qn("w:spacing"), qn("w:ind"), qn("w:jc"))), None)
    if nastepny is not None:
        nastepny.addprevious(zakaz)
    else:
        ppr_stron.append(zakaz)
    stopka_ze_stronami(doc, "Umowa o świadczenie usług serwisowych")
    doc.add_paragraph("Umowa o świadczenie usług serwisowych", style="Title")
    doc.add_paragraph("zawarta w Łodzi w dniu 12 października 2026 r.", style="Subtitle")
    doc.add_paragraph("pomiędzy:", style="Strony umowy")
    doc.add_paragraph(
        "Przykładową Spółką z o.o. z siedzibą w Łodzi przy ul. Piotrkowskiej 120, wpisaną do rejestru "
        "przedsiębiorców KRS pod numerem 0000123456, NIP 725-000-00-00, reprezentowaną przez Marka "
        "Wiśniewskiego – Prezesa Zarządu, zwaną dalej „Zleceniobiorcą”,", style="Strony umowy")
    doc.add_paragraph("a", style="Strony umowy")
    doc.add_paragraph(
        "Drugą Przykładową Spółką z o.o. z siedzibą w Warszawie przy ul. Długiej 15, wpisaną do rejestru "
        "przedsiębiorców KRS pod numerem 0000654321, NIP 525-000-00-00, reprezentowaną przez Katarzynę "
        "Nowak – Dyrektora Zakupów, zwaną dalej „Zleceniodawcą”.", style="Strony umowy")
    doc.add_paragraph("Przedmiot umowy", style="Paragraf umowy")
    doc.add_paragraph("Zleceniobiorca zobowiązuje się do świadczenia na rzecz Zleceniodawcy usług serwisowych "
                      "obejmujących:", style="Ustęp umowy")
    doc.add_paragraph("przeglądy okresowe urządzeń wskazanych w załączniku nr 1,", style="Punkt umowy")
    doc.add_paragraph("usuwanie awarii w terminach określonych w ust. 3,", style="Punkt umowy")
    doc.add_paragraph("dostawę części zamiennych niezbędnych do naprawy.", style="Punkt umowy")
    doc.add_paragraph("Usługi są świadczone w lokalizacjach Zleceniodawcy wymienionych w załączniku nr 1.",
                      style="Ustęp umowy")
    doc.add_paragraph("Czas reakcji na zgłoszenie awarii wynosi:", style="Ustęp umowy")
    doc.add_paragraph("dla awarii krytycznych – 4 godziny robocze,", style="Punkt umowy")
    doc.add_paragraph("dla pozostałych awarii – 2 dni robocze.", style="Punkt umowy")
    doc.add_paragraph("Wynagrodzenie", style="Paragraf umowy")
    doc.add_paragraph("Miesięczne wynagrodzenie ryczałtowe wynosi 12 400,00 zł netto i jest płatne w terminie "
                      "14 dni od doręczenia faktury.", style="Ustęp umowy")
    doc.add_paragraph("Do wynagrodzenia doliczany jest podatek od towarów i usług według stawki obowiązującej "
                      "w dniu wystawienia faktury.", style="Ustęp umowy")
    doc.add_paragraph("Postanowienia końcowe", style="Paragraf umowy")
    doc.add_paragraph("Zmiany umowy wymagają formy pisemnej pod rygorem nieważności.", style="Ustęp umowy")
    doc.add_paragraph("Umowę sporządzono w dwóch jednobrzmiących egzemplarzach, po jednym dla każdej ze stron.",
                      style="Ustęp umowy")
    tab = doc.add_table(rows=2, cols=2)
    tab.autofit = False
    for i, tekst in enumerate(("Zleceniobiorca", "Zleceniodawca")):
        komorka = tab.rows[0].cells[i]
        komorka.width = Mm(80)
        komorka.paragraphs[0].style = doc.styles["Strony umowy"]
        komorka.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        komorka.paragraphs[0].paragraph_format.space_before = Pt(12)
        komorka.paragraphs[0].add_run(tekst).bold = True
        linia = tab.rows[1].cells[i]
        linia.width = Mm(80)
        akapit = linia.paragraphs[0]
        akapit.style = doc.styles["Strony umowy"]
        akapit.alignment = WD_ALIGN_PARAGRAPH.CENTER
        akapit.paragraph_format.space_before = Pt(30)
        akapit.add_run("………………………………")
    doc.core_properties.title = "Umowa o świadczenie usług serwisowych"
    doc.save(Path(wynik) / "szablon-umowa.docx")


KLIENCI = [("Hurtownia Północ", "Północ", 4820, 5310), ("Sieć Handlowa Centrum", "Centrum", 4105, 4660),
           ("Zakłady Przemysłowe Południe", "Południe", 3890, 3720), ("Dystrybutor Zachód", "Zachód", 3210, 3555),
           ("Handel Wschód", "Wschód", 2760, 3040), ("Centrum Logistyczne Śląsk", "Południe", 2430, 2985),
           ("Spółdzielnia Nadmorska", "Północ", 1980, 2140), ("Grupa Zakupowa Mazowsze", "Centrum", 1640, 1615)]


def zestawienie(wynik):
    import xlsxwriter
    skoroszyt = xlsxwriter.Workbook(str(Path(wynik) / "szablon-zestawienie.xlsx"))
    skoroszyt.set_properties({"title": "Sprzedaż według klientów, III kwartał 2026", "author": "Dział Sprzedaży"})
    baza = {"font_name": "Calibri", "font_size": 10.5, "font_color": "#" + TEKST, "valign": "vcenter"}

    def format_komorki(**opcje):
        return skoroszyt.add_format({**baza, **opcje})

    tytul = format_komorki(bold=True, font_size=16, font_color="#" + ATRAMENT)
    uwaga = format_komorki(font_size=9.5, font_color="#" + PRZYGASZONY)
    naglowek = format_komorki(bold=True, font_color="#" + ATRAMENT, bg_color="#" + TLO, bottom=2,
                              bottom_color="#" + AKCENT, top=2, top_color="#" + AKCENT, text_wrap=True)
    naglowek_liczb = format_komorki(bold=True, font_color="#" + ATRAMENT, bg_color="#" + TLO, bottom=2,
                                    bottom_color="#" + AKCENT, top=2, top_color="#" + AKCENT, align="right",
                                    text_wrap=True)
    tekst = format_komorki(bottom=1, bottom_color="#" + KRESKA)
    kwota = format_komorki(num_format="#,##0", bottom=1, bottom_color="#" + KRESKA)
    procent = format_komorki(num_format="+0.0%;-0.0%;0.0%", bottom=1, bottom_color="#" + KRESKA)
    udzial = format_komorki(num_format="0.0%", bottom=1, bottom_color="#" + KRESKA)
    suma_tekst = format_komorki(bold=True, top=2, top_color="#" + AKCENT, bottom=2, bottom_color="#" + AKCENT)
    suma_kwota = format_komorki(bold=True, num_format="#,##0", top=2, top_color="#" + AKCENT, bottom=2,
                                bottom_color="#" + AKCENT)
    suma_procent = format_komorki(bold=True, num_format="+0.0%;-0.0%;0.0%", top=2, top_color="#" + AKCENT,
                                  bottom=2, bottom_color="#" + AKCENT)
    suma_udzial = format_komorki(bold=True, num_format="0.0%", top=2, top_color="#" + AKCENT, bottom=2,
                                 bottom_color="#" + AKCENT)
    arkusz = skoroszyt.add_worksheet("Sprzedaż")
    arkusz.hide_gridlines(2)
    arkusz.set_column("A:A", 29)
    arkusz.set_column("B:B", 12)
    arkusz.set_column("C:D", 13)
    arkusz.set_column("E:F", 13)
    arkusz.set_row(0, 26)
    arkusz.write("A1", "Sprzedaż według klientów, III kwartał 2026", tytul)
    arkusz.write("A2", "Kwoty netto w tys. zł; dane z systemu zamówień, stan na 30 września 2026.", uwaga)
    arkusz.set_row(3, 32)
    for kolumna, (nazwa, liczbowa) in enumerate((("Klient", False), ("Region", False), ("II kw. 2026", True),
                                                 ("III kw. 2026", True), ("Zmiana kw./kw.", True),
                                                 ("Udział w sprzedaży", True))):
        arkusz.write(3, kolumna, nazwa, naglowek_liczb if liczbowa else naglowek)
    pierwszy = 5
    ostatni = pierwszy + len(KLIENCI) - 1
    suma_iii = sum(k[3] for k in KLIENCI)
    suma_ii = sum(k[2] for k in KLIENCI)
    for i, (nazwa, region, ii, iii) in enumerate(KLIENCI):
        wiersz = pierwszy + i
        arkusz.write(wiersz - 1, 0, nazwa, tekst)
        arkusz.write(wiersz - 1, 1, region, tekst)
        arkusz.write_number(wiersz - 1, 2, ii, kwota)
        arkusz.write_number(wiersz - 1, 3, iii, kwota)
        arkusz.write_formula(wiersz - 1, 4, f"=(D{wiersz}-C{wiersz})/C{wiersz}", procent, (iii - ii) / ii)
        arkusz.write_formula(wiersz - 1, 5, f"=D{wiersz}/D${ostatni + 1}", udzial, iii / suma_iii)
    suma = ostatni
    arkusz.write(suma, 0, "Razem", suma_tekst)
    arkusz.write(suma, 1, "", suma_tekst)
    arkusz.write_formula(suma, 2, f"=SUM(C{pierwszy}:C{ostatni})", suma_kwota, suma_ii)
    arkusz.write_formula(suma, 3, f"=SUM(D{pierwszy}:D{ostatni})", suma_kwota, suma_iii)
    arkusz.write_formula(suma, 4, f"=(D{ostatni + 1}-C{ostatni + 1})/C{ostatni + 1}", suma_procent,
                         (suma_iii - suma_ii) / suma_ii)
    arkusz.write_formula(suma, 5, f"=SUM(F{pierwszy}:F{ostatni})", suma_udzial, 1.0)
    arkusz.conditional_format(f"E{pierwszy}:E{ostatni}", {"type": "cell", "criteria": "<", "value": 0,
                                                          "format": skoroszyt.add_format({"font_color": "#B3261E",
                                                                                          "bold": True})})
    arkusz.conditional_format(f"F{pierwszy}:F{ostatni}", {"type": "data_bar", "bar_color": "#9DB8C0",
                                                          "bar_solid": True, "bar_no_border": True,
                                                          "min_type": "num", "min_value": 0,
                                                          "max_type": "num", "max_value": 0.4})
    arkusz.freeze_panes(4, 1)
    arkusz.autofilter(3, 0, ostatni - 1, 5)
    arkusz.set_paper(9)
    arkusz.set_portrait()
    arkusz.fit_to_pages(1, 0)
    arkusz.repeat_rows(3)
    arkusz.set_margins(left=0.6, right=0.6, top=0.9, bottom=0.9)
    arkusz.set_footer("&L&8Sprzedaż według klientów&R&8Strona &P z &N")
    arkusz2 = skoroszyt.add_worksheet("Wykres")
    arkusz2.hide_gridlines(2)
    wykres = skoroszyt.add_chart({"type": "bar"})
    for kolumna, kolor, nazwa in ((2, "#" + SERIA_TLA, "II kw. 2026"), (3, "#" + AKCENT, "III kw. 2026")):
        litera = "CD"[kolumna - 2]
        wykres.add_series({"name": nazwa, "categories": f"=Sprzedaż!$A${pierwszy}:$A${ostatni}",
                           "values": f"=Sprzedaż!${litera}${pierwszy}:${litera}${ostatni}",
                           "fill": {"color": kolor}, "border": {"none": True}, "gap": 60, "overlap": -5})
    wykres.set_title({"name": "Sprzedaż według klientów (tys. zł)",
                      "name_font": {"name": "Calibri", "size": 13, "bold": True, "color": "#" + ATRAMENT}})
    wykres.set_legend({"position": "top", "font": {"name": "Calibri", "size": 10, "color": "#" + PRZYGASZONY}})
    wykres.set_x_axis({"num_font": {"name": "Calibri", "size": 9, "color": "#" + PRZYGASZONY},
                       "num_format": "#,##0", "line": {"none": True},
                       "major_gridlines": {"visible": True, "line": {"color": "#E3E8EC", "width": 0.75}}})
    wykres.set_y_axis({"num_font": {"name": "Calibri", "size": 10, "color": "#" + TEKST}, "reverse": True, "crossing": "max",
                       "line": {"color": "#" + KRESKA}})
    wykres.set_chartarea({"border": {"none": True}})
    wykres.set_size({"width": 720, "height": 460})
    arkusz2.set_paper(9)
    arkusz2.set_landscape()
    arkusz2.fit_to_pages(1, 1)
    arkusz2.insert_chart("A1", wykres)
    skoroszyt.close()


def prezentacja(wynik):
    import copy

    from lxml import etree
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.dml.color import RGBColor as Kolor
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
    from pptx.enum.shapes import MSO_SHAPE, PP_PLACEHOLDER
    from pptx.enum.text import PP_ALIGN
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    from pptx.util import Inches, Pt as Punkt

    ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
          "p": "http://schemas.openxmlformats.org/presentationml/2006/main"}
    prez = Presentation()
    prez.slide_width, prez.slide_height = Inches(13.333), Inches(7.5)
    prez.core_properties.title = "Wyniki sprzedaży, III kwartał 2026"
    prez.core_properties.language = "pl-PL"
    wzorzec = prez.slide_master
    motyw = wzorzec.part.part_related_by(RT.THEME)
    drzewo = etree.fromstring(motyw.blob)
    for rodzaj in ("majorFont", "minorFont"):
        glowny = drzewo.find(f".//a:{rodzaj}/a:latin", ns)
        glowny.set("typeface", KROJ_NAGLOWKOW)
    kolory = {"dk2": ATRAMENT, "lt2": TLO, "accent1": AKCENT, "accent2": SERIA_TLA, "accent3": "C9822B",
              "accent4": "5B6770", "accent5": "7FC4D1", "accent6": "B3261E"}
    for nazwa, wartosc in kolory.items():
        wezel = drzewo.find(f".//a:clrScheme/a:{nazwa}", ns)
        for dziecko in list(wezel):
            wezel.remove(dziecko)
        etree.SubElement(wezel, "{%s}srgbClr" % ns["a"]).set("val", wartosc)
    motyw._blob = etree.tostring(drzewo, xml_declaration=True, encoding="UTF-8", standalone=True)

    styl_tekstu = wzorzec.element.find("p:txStyles", ns)
    tytul = styl_tekstu.find("p:titleStyle/a:lvl1pPr", ns)
    tytul.set("algn", "l")
    ustawienie = tytul.find("a:defRPr", ns)
    ustawienie.set("sz", "3200")
    ustawienie.set("b", "1")
    for dziecko in list(ustawienie):
        ustawienie.remove(dziecko)
    wypelnienie = etree.SubElement(ustawienie, "{%s}solidFill" % ns["a"])
    etree.SubElement(wypelnienie, "{%s}schemeClr" % ns["a"]).set("val", "tx2")
    etree.SubElement(ustawienie, "{%s}latin" % ns["a"]).set("typeface", "+mj-lt")
    rozmiary = {1: 2400, 2: 2000, 3: 1800, 4: 1600, 5: 1600}
    for poz, rozmiar in rozmiary.items():
        wezel = styl_tekstu.find(f"p:bodyStyle/a:lvl{poz}pPr", ns)
        wezel.set("marL", str(342900 * poz))
        wezel.set("indent", "-285750")
        for tag in ("buChar", "buClr", "buFont"):
            for el in wezel.findall(f"a:{tag}", ns):
                wezel.remove(el)
        for el in wezel.findall("a:lnSpc", ns) + wezel.findall("a:spcBef", ns):
            wezel.remove(el)
        interlinia = etree.Element("{%s}lnSpc" % ns["a"])
        etree.SubElement(interlinia, "{%s}spcPct" % ns["a"]).set("val", "110000")
        przed = etree.Element("{%s}spcBef" % ns["a"])
        etree.SubElement(przed, "{%s}spcPts" % ns["a"]).set("val", "900" if poz == 1 else "400")
        wezel.insert(0, przed)
        wezel.insert(0, interlinia)
        kolor_punktora = etree.Element("{%s}buClr" % ns["a"])
        etree.SubElement(kolor_punktora, "{%s}srgbClr" % ns["a"]).set("val", AKCENT)
        znak = etree.Element("{%s}buChar" % ns["a"])
        znak.set("char", "•" if poz == 1 else "–")
        wezel.insert(2, kolor_punktora)
        wezel.insert(3, znak)
        ust = wezel.find("a:defRPr", ns)
        ust.set("sz", str(rozmiar))
        for dziecko in list(ust):
            ust.remove(dziecko)
        wyp = etree.SubElement(ust, "{%s}solidFill" % ns["a"])
        etree.SubElement(wyp, "{%s}srgbClr" % ns["a"]).set("val", TEKST)
        etree.SubElement(ust, "{%s}latin" % ns["a"]).set("typeface", "+mn-lt")

    def polozenie(ksztalt, lewo, gora, szer, wys):
        ksztalt.left, ksztalt.top, ksztalt.width, ksztalt.height = (Inches(lewo), Inches(gora), Inches(szer),
                                                                    Inches(wys))

    for ksztalt in wzorzec.placeholders:
        if ksztalt.placeholder_format.type == PP_PLACEHOLDER.TITLE:
            polozenie(ksztalt, 0.9, 0.6, 11.53, 1.15)
        elif ksztalt.placeholder_format.type == PP_PLACEHOLDER.BODY:
            polozenie(ksztalt, 0.9, 2.0, 11.53, 4.5)
        elif ksztalt.placeholder_format.type == PP_PLACEHOLDER.SLIDE_NUMBER:
            polozenie(ksztalt, 11.43, 6.9, 1.0, 0.35)
        elif ksztalt.placeholder_format.type == PP_PLACEHOLDER.FOOTER:
            polozenie(ksztalt, 0.9, 6.9, 7.0, 0.35)
        elif ksztalt.placeholder_format.type == PP_PLACEHOLDER.DATE:
            polozenie(ksztalt, 8.3, 6.9, 2.8, 0.35)
    zachowaj = {"Title Slide", "Title and Content", "Section Header", "Two Content", "Title Only", "Blank"}
    for uklad in list(prez.slide_layouts):
        if uklad.name not in zachowaj:
            prez.slide_layouts.remove(uklad)
    ukladu = {uklad.name: uklad for uklad in prez.slide_layouts}

    def wiersz_ukladu(uklad, rodzaj_ksztaltu, lewo, gora, szer, wys):
        for ksztalt in uklad.placeholders:
            if ksztalt.placeholder_format.type in rodzaj_ksztaltu:
                polozenie(ksztalt, lewo, gora, szer, wys)

    TYTUL = (PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE)
    for nazwa in ("Title and Content", "Two Content", "Title Only"):
        wiersz_ukladu(ukladu[nazwa], TYTUL, 0.9, 0.6, 11.53, 1.15)
    wiersz_ukladu(ukladu["Title and Content"], (PP_PLACEHOLDER.OBJECT,), 0.9, 2.0, 11.53, 4.5)
    dwa = [k for k in ukladu["Two Content"].placeholders if k.placeholder_format.type == PP_PLACEHOLDER.OBJECT]
    polozenie(dwa[0], 0.9, 2.0, 5.9, 4.5)
    polozenie(dwa[1], 7.2, 2.0, 5.23, 4.5)
    tytulowy = ukladu["Title Slide"]
    wiersz_ukladu(tytulowy, TYTUL, 0.9, 2.6, 10.5, 1.7)
    wiersz_ukladu(tytulowy, (PP_PLACEHOLDER.SUBTITLE,), 0.9, 4.5, 10.5, 1.0)
    sekcja = ukladu["Section Header"]
    wiersz_ukladu(sekcja, TYTUL, 0.9, 2.9, 10.5, 1.4)
    wiersz_ukladu(sekcja, (PP_PLACEHOLDER.BODY,), 0.9, 4.4, 10.5, 1.0)

    def styl_poziomu(ksztalt, rozmiar, kolor, pogrubienie=False, bez_punktora=False):
        tresc = ksztalt._element.txBody
        lista = tresc.find("a:lstStyle", ns)
        if lista is None:
            lista = etree.Element("{%s}lstStyle" % ns["a"])
            tresc.find("a:bodyPr", ns).addnext(lista)
        for dziecko in list(lista):
            lista.remove(dziecko)
        poziom1 = etree.SubElement(lista, "{%s}lvl1pPr" % ns["a"])
        poziom1.set("algn", "l")
        if bez_punktora:
            poziom1.set("marL", "0")
            poziom1.set("indent", "0")
            etree.SubElement(poziom1, "{%s}buNone" % ns["a"])
        ust = etree.SubElement(poziom1, "{%s}defRPr" % ns["a"])
        ust.set("sz", str(int(rozmiar * 100)))
        ust.set("b", "1" if pogrubienie else "0")
        wyp = etree.SubElement(ust, "{%s}solidFill" % ns["a"])
        etree.SubElement(wyp, "{%s}srgbClr" % ns["a"]).set("val", kolor)

    def stylizuj_ukladu(uklad, rozmiar_tytulu, kolor_tytulu, kolor_podtytulu=None, kotwica=None):
        for ksztalt in uklad.placeholders:
            rodzaj = ksztalt.placeholder_format.type
            if rodzaj in TYTUL:
                styl_poziomu(ksztalt, rozmiar_tytulu, kolor_tytulu, True)
                if kotwica:
                    ksztalt.text_frame.vertical_anchor = kotwica
            elif rodzaj in (PP_PLACEHOLDER.SUBTITLE, PP_PLACEHOLDER.BODY) and kolor_podtytulu:
                styl_poziomu(ksztalt, 22, kolor_podtytulu, False, True)

    from pptx.enum.text import MSO_ANCHOR
    stylizuj_ukladu(tytulowy, 44, "FFFFFF", "C9D6DC", MSO_ANCHOR.TOP)
    stylizuj_ukladu(sekcja, 38, "FFFFFF", "C9D6DC", MSO_ANCHOR.TOP)
    for nazwa in ("Title and Content", "Two Content", "Title Only"):
        stylizuj_ukladu(ukladu[nazwa], 32, ATRAMENT, None, MSO_ANCHOR.TOP)
    for uklad in (tytulowy, sekcja):
        uklad.background.fill.solid()
        uklad.background.fill.fore_color.rgb = Kolor.from_string(ATRAMENT)

    def pasek_akcentu(uklad, kolor_hex, gora):
        pomocniczy = prez.slides.add_slide(ukladu["Blank"])
        pasek = pomocniczy.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.0), Inches(gora), Inches(0.8),
                                            Inches(0.08))
        pasek.fill.solid()
        pasek.fill.fore_color.rgb = Kolor.from_string(kolor_hex)
        pasek.line.fill.background()
        pasek.name = "Pasek akcentu"
        uklad.shapes._spTree.append(copy.deepcopy(pasek._element))
        identyfikator = prez.slides._sldIdLst[-1]
        prez.part.drop_rel(identyfikator.rId)
        prez.slides._sldIdLst.remove(identyfikator)

    for nazwa in ("Title and Content", "Two Content", "Title Only"):
        pasek_akcentu(ukladu[nazwa], AKCENT, 0.42)
    pasek_akcentu(tytulowy, "7FC4D1", 2.4)
    pasek_akcentu(sekcja, "7FC4D1", 2.7)

    def numer_slajdu(slajd):
        for ksztalt in slajd.slide_layout.placeholders:
            if ksztalt.placeholder_format.type == PP_PLACEHOLDER.SLIDE_NUMBER:
                slajd.shapes._spTree.append(copy.deepcopy(ksztalt._element))
                return

    def nowy_slajd(nazwa_ukladu, tytul_tekst):
        slajd = prez.slides.add_slide(ukladu[nazwa_ukladu])
        slajd.shapes.title.text = tytul_tekst
        if nazwa_ukladu not in ("Title Slide", "Section Header"):
            numer_slajdu(slajd)
        return slajd

    def punkty(ksztalt, linie):
        ramka = ksztalt.text_frame
        ramka.text = linie[0]
        for linia in linie[1:]:
            ramka.add_paragraph().text = linia

    s = nowy_slajd("Title Slide", "Wyniki sprzedaży")
    s.placeholders[1].text = "III kwartał 2026 · Dział Sprzedaży · 12 października 2026"
    s = nowy_slajd("Title and Content", "Sprzedaż wzrosła o 12%, ale spadł udział nowych klientów")
    punkty(s.placeholders[1], ["Sprzedaż wyniosła 48,2 mln zł, o 5,2 mln zł więcej niż w II kwartale",
                               "Usługi serwisowe dały 41% przychodów i rosły najszybciej",
                               "Udział nowych klientów spadł do 9%, najniżej od dwóch lat",
                               "Otwartych zamówień jest 214; 37 czeka na części od dwóch dostawców"])
    s = nowy_slajd("Two Content", "Usługi serwisowe są największym źródłem przychodów")
    miejsca = [k for k in s.placeholders if k.placeholder_format.idx in (1, 2)]
    punkty(miejsca[0], ["Serwis: 19,8 mln zł (+18%)", "Urządzenia: 16,3 mln zł (+4%)",
                        "Części: 8,1 mln zł (+9%)", "Szkolenia: 4,0 mln zł (+22%)"])
    dane = CategoryChartData()
    dane.categories = ["Serwis", "Urządzenia", "Części", "Szkolenia"]
    dane.add_series("Przychód (mln zł)", (19.8, 16.3, 8.1, 4.0))
    ramka_wykresu = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.2), Inches(2.0), Inches(5.23),
                                       Inches(4.5), dane)
    miejsca[1]._element.getparent().remove(miejsca[1]._element)
    wykres = ramka_wykresu.chart
    wykres.has_legend = False
    wykres.has_title = False
    wykres.font.size = Punkt(12)
    wykres.font.name = KROJ_NAGLOWKOW
    wykres.font.color.rgb = Kolor.from_string(PRZYGASZONY)
    wykres.plots[0].gap_width = 60
    wykres.plots[0].has_data_labels = True
    etykiety = wykres.plots[0].data_labels
    etykiety.font.size = Punkt(13)
    etykiety.font.bold = True
    etykiety.font.color.rgb = Kolor.from_string(ATRAMENT)
    etykiety.number_format = "0.0"
    etykiety.number_format_is_linked = False
    seria = wykres.plots[0].series[0]
    seria.format.fill.solid()
    seria.format.fill.fore_color.rgb = Kolor.from_string(SERIA_TLA)
    punkt = seria.points[0]
    punkt.format.fill.solid()
    punkt.format.fill.fore_color.rgb = Kolor.from_string(AKCENT)
    os_wartosci = wykres.value_axis
    os_wartosci.visible = False
    os_wartosci.has_major_gridlines = False
    wykres.category_axis.format.line.color.rgb = Kolor.from_string(KRESKA)
    wykres.category_axis.tick_labels.font.size = Punkt(13)
    s = nowy_slajd("Title Only", "Pięciu największych klientów dało 62% sprzedaży")
    wiersze = [("Klient", "Region", "III kw. (tys. zł)", "Udział"),
               ("Hurtownia Północ", "Północ", "5 310", "19,6%"), ("Sieć Handlowa Centrum", "Centrum", "4 660", "17,2%"),
               ("Zakłady Przemysłowe Południe", "Południe", "3 720", "13,8%"),
               ("Dystrybutor Zachód", "Zachód", "3 555", "13,2%"), ("Handel Wschód", "Wschód", "3 040", "11,2%")]
    tabela_ksztalt = s.shapes.add_table(len(wiersze), 4, Inches(0.9), Inches(2.1), Inches(11.53), Inches(3.6))
    tab = tabela_ksztalt.table
    tab.horz_banding = False
    tab.first_row = True
    for i, szer in enumerate((5.2, 2.4, 2.4, 1.53)):
        tab.columns[i].width = Inches(szer)
    for r, dane_wiersza in enumerate(wiersze):
        tab.rows[r].height = Inches(0.6)
        for c, tekst in enumerate(dane_wiersza):
            komorka = tab.cell(r, c)
            komorka.text = tekst
            akapit = komorka.text_frame.paragraphs[0]
            akapit.font.size = Punkt(18)
            akapit.font.bold = r == 0
            akapit.font.color.rgb = Kolor.from_string(ATRAMENT if r == 0 else TEKST)
            akapit.alignment = PP_ALIGN.RIGHT if c >= 2 else PP_ALIGN.LEFT
            komorka.vertical_anchor = MSO_ANCHOR.MIDDLE
            komorka.fill.solid()
            komorka.fill.fore_color.rgb = Kolor.from_string(TLO if r == 0 else "FFFFFF")
            wlasciwosci = komorka._tc.get_or_add_tcPr()
            for strona in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                for el in wlasciwosci.findall(strona, ns):
                    wlasciwosci.remove(el)
            for strona in ("lnL", "lnR", "lnT", "lnB"):
                linia = etree.Element("{%s}%s" % (ns["a"], strona))
                if strona == "lnB":
                    linia.set("w", "12700")
                    wyp = etree.SubElement(linia, "{%s}solidFill" % ns["a"])
                    etree.SubElement(wyp, "{%s}srgbClr" % ns["a"]).set("val", KRESKA)
                else:
                    linia.set("w", "0")
                    etree.SubElement(linia, "{%s}noFill" % ns["a"])
                wlasciwosci.insert(["lnL", "lnR", "lnT", "lnB"].index(strona), linia)
    s = nowy_slajd("Section Header", "Decyzje na czwarty kwartał")
    s.placeholders[1].text = "Trzy sprawy do rozstrzygnięcia przed planowaniem"
    s = nowy_slajd("Title and Content", "Zarząd powinien rozstrzygnąć trzy sprawy")
    punkty(s.placeholders[1], ["Zatwierdzić drugiego dostawcę kluczowych części",
                               "Ustalić okno zmian zakresu zamówienia",
                               "Przydzielić budżet na pozyskanie nowych klientów"])
    prez.save(str(Path(wynik) / "szablon-prezentacja.pptx"))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    katalog = Path(sys.argv[1])
    katalog.mkdir(parents=True, exist_ok=True)
    wybrane = sys.argv[2:] or ["raport", "pismo", "umowa"]
    budowniczowie = {"raport": raport, "pismo": pismo, "umowa": umowa, "zestawienie": zestawienie,
                     "prezentacja": prezentacja}
    typografia = Path(__file__).with_name("typografia-dokumentu.py")
    pliki = {"raport": "szablon-raport.docx", "pismo": "szablon-pismo.docx", "umowa": "szablon-umowa.docx",
             "prezentacja": "szablon-prezentacja.pptx"}
    for nazwa in wybrane:
        budowniczowie[nazwa](katalog)
        if nazwa in pliki:
            plik = str(katalog / pliki[nazwa])
            subprocess.run([sys.executable, str(typografia), plik, plik], check=True, capture_output=True)
        print("zbudowano", nazwa)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/buduj-szablony.py`
