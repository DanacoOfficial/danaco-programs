#!/usr/bin/env python3
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/kontrola-struktury.py
#
# Maszynowa ocena budowy pliku Office, zanim spojrzysz na wygląd: czy dokument ma style zamiast formatowania
# ręcznego, czy tabele i obrazy mają opisy, czy w arkuszu są wartości i formaty, czy slajdy mają tytuły.
# Użycie: python-dokumenty-2 kontrola-struktury.py PLIK.docx|PLIK.xlsx|PLIK.pptx [--json]
# Kod wyjścia: 0 brak błędów, 1 są błędy (poziom BŁĄD), 2 błędne użycie. Poziomy: BŁĄD, UWAGA, INFO.
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

NS_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
KROJE_Z_ZAMIENNIKIEM = {"Calibri", "Cambria", "Arial", "Times New Roman", "Courier New"}
POJEDYNCZE_SPOJNIKI = re.compile(r"(?<![\wąćęłńóśźż])[aiouwzAIOUWZ] (?=\S)")


class Raport:
    def __init__(self):
        self.pozycje = []

    def dodaj(self, poziom, kod, opis):
        self.pozycje.append({"poziom": poziom, "kod": kod, "opis": opis})

    def liczba(self, poziom):
        return sum(1 for p in self.pozycje if p["poziom"] == poziom)


def kontrola_docx(sciezka, r):
    from docx import Document
    doc = Document(sciezka)
    akapity = doc.paragraphs
    r.dodaj("INFO", "zakres", f"akapitów {len(akapity)}, tabel {len(doc.tables)}, "
                              f"obrazów {len(doc.inline_shapes)}, sekcji {len(doc.sections)}")
    for numer, sekcja in enumerate(doc.sections, 1):
        szer_mm, wys_mm = sekcja.page_width.mm, sekcja.page_height.mm
        if not (abs(szer_mm - 210) < 2 and abs(wys_mm - 297) < 2) and not (abs(szer_mm - 297) < 2 and abs(wys_mm - 210) < 2):
            r.dodaj("UWAGA", "format-papieru", f"sekcja {numer}: {szer_mm:.0f} x {wys_mm:.0f} mm zamiast A4 "
                                               f"(python-docx domyślnie tworzy Letter)")
    style = Counter(a.style.name for a in akapity if a.text.strip())
    r.dodaj("INFO", "style", ", ".join(f"{n}: {k}" for n, k in style.most_common(8)))
    niepuste = [a for a in akapity if a.text.strip()]
    zwykle = style.get("Normal", 0) + style.get("Body Text", 0)
    if niepuste and len(style) == 1 and "Normal" in style and len(niepuste) > 8:
        r.dodaj("BŁĄD", "brak-stylow", "cały tekst w stylu Normal: dokument nie ma nagłówków ani innych stylów")
    naglowki = [a for a in akapity if a.style.name.startswith("Heading") and a.text.strip()]
    poziomy = [int(a.style.name.split()[-1]) for a in naglowki if a.style.name.split()[-1].isdigit()]
    for poprzedni, biezacy in zip(poziomy, poziomy[1:]):
        if biezacy > poprzedni + 1:
            r.dodaj("BŁĄD", "przeskok-poziomu", f"nagłówek poziomu {poprzedni} i zaraz poziomu {biezacy}")
            break
    udawane = [a.text.strip()[:50] for a in niepuste
               if a.style.name in ("Normal", "Body Text") and len(a.text.strip()) <= 80 and a.runs and all(p.bold for p in a.runs if p.text.strip())
               and not a.text.strip().endswith((".", ":", ";", ","))]
    if udawane:
        r.dodaj("UWAGA", "udawane-naglowki", f"{len(udawane)} krótkich akapitów w całości pogrubionych w stylu "
                                              f"zwykłym, np. {udawane[0]!r}: użyj stylu nagłówka")
    puste = 0
    najdluzsza = 0
    seria = 0
    for a in akapity:
        if a.text.strip() or a._p.xpath(".//w:drawing|.//w:br[@w:type='page']|.//w:sectPr"):
            seria = 0
            continue
        puste += 1
        seria += 1
        najdluzsza = max(najdluzsza, seria)
    if puste > 3 and najdluzsza >= 2:
        r.dodaj("UWAGA", "puste-akapity", f"{puste} pustych akapitów, w tym {najdluzsza} pod rząd: odstęp ustaw "
                                           f"w stylu (przed, po), a nie klawiszem Enter")
    bezposrednie = 0
    wszystkie = 0
    kroje = Counter()
    for a in akapity:
        for przebieg in a.runs:
            if not przebieg.text.strip():
                continue
            wszystkie += 1
            wl = przebieg._r.rPr
            if wl is not None and (wl.rFonts is not None or wl.sz is not None or wl.color is not None):
                bezposrednie += 1
                if wl.rFonts is not None and wl.rFonts.get(NS_W + "ascii"):
                    kroje[wl.rFonts.get(NS_W + "ascii")] += 1
    if wszystkie and bezposrednie / wszystkie > 0.25:
        r.dodaj("UWAGA", "formatowanie-reczne", f"{bezposrednie} z {wszystkie} przebiegów tekstu ma krój, rozmiar "
                                                f"lub kolor wpisany wprost ({bezposrednie * 100 // wszystkie}%): "
                                                f"przenieś do stylów")
    if len(kroje) > 2:
        r.dodaj("UWAGA", "kroje", "kroje wpisane wprost: " + ", ".join(kroje))
    reczna_numeracja = [a.text.strip()[:40] for a in niepuste
                        if a.style.name in ("Normal", "Body Text") and re.match(r"^(\d+[.)]|[a-z]\)|[-•–·])\s", a.text.strip())]
    if len(reczna_numeracja) >= 3:
        r.dodaj("UWAGA", "numeracja-reczna", f"{len(reczna_numeracja)} akapitów zaczyna się od wpisanego "
                                              f"numeru lub punktora, np. {reczna_numeracja[0]!r}: użyj listy")
    tekst = "\n".join(a.text for a in akapity)
    typografia = {
        "proste cudzysłowy": tekst.count('"'),
        "dywiz jako myślnik": len(re.findall(r" - ", tekst)),
        "podwójne spacje": len(re.findall(r"\S  +\S", tekst)),
        "spójnik na końcu wiersza (brak twardej spacji)": len(POJEDYNCZE_SPOJNIKI.findall(tekst)),
    }
    for nazwa, ile in typografia.items():
        if ile:
            r.dodaj("UWAGA", "typografia", f"{nazwa}: {ile}; popraw typografia-dokumentu.py")
    bez_opisu = [i for i, ksztalt in enumerate(doc.inline_shapes)
                 if not (ksztalt._inline.docPr.get("descr") or "").strip()]
    if bez_opisu:
        r.dodaj("BŁĄD", "obraz-bez-opisu", f"{len(bez_opisu)} obrazów bez tekstu alternatywnego")
    for numer, tabela in enumerate(doc.tables, 1):
        naglowek = tabela.rows[0]._tr.xpath("./w:trPr/w:tblHeader")
        if len(tabela.rows) > 2 and not naglowek:
            r.dodaj("UWAGA", "tabela-bez-naglowka", f"tabela {numer} ma {len(tabela.rows)} wierszy i nie ma "
                                                     f"powtarzanego wiersza nagłówka")
        if len(tabela.rows) > 2 and (tabela.style is None or tabela.style.name in ("Normal Table", "Table Normal")):
            r.dodaj("UWAGA", "tabela-bez-stylu", f"tabela {numer} bez stylu tabeli")
        if any(c.width is None for c in tabela.rows[0].cells):
            r.dodaj("UWAGA", "tabela-szerokosci", f"tabela {numer} bez jawnych szerokości kolumn")
    korpus = doc.element.xml
    zmiany = len(re.findall(r"<w:(ins|del) ", korpus))
    if zmiany:
        r.dodaj("BŁĄD", "zmiany-sledzone", f"{zmiany} nieakceptowanych zmian śledzonych w pliku do wysyłki")
    with zipfile.ZipFile(sciezka) as z:
        if "word/comments.xml" in z.namelist():
            r.dodaj("BŁĄD", "komentarze", "w pliku są komentarze recenzenta")
    if not (doc.core_properties.title or "").strip():
        r.dodaj("UWAGA", "tytul-dokumentu", "pusta właściwość Tytuł: czytniki ekranu i PDF/A ją pokazują")
    if "w:lang" not in doc.styles.element.xml:
        r.dodaj("UWAGA", "jezyk", "brak języka w stylach: pisownia i dzielenie wyrazów nie będą polskie")
    if len(doc.sections) == 1 and not any(p.text.strip() for p in doc.sections[0].footer.paragraphs) \
            and len(akapity) > 40:
        r.dodaj("UWAGA", "stopka", "długi dokument bez stopki z numerem strony")


def kontrola_xlsx(sciezka, r):
    import openpyxl
    wartosci = openpyxl.load_workbook(sciezka, data_only=True)
    wzory = openpyxl.load_workbook(sciezka)
    r.dodaj("INFO", "zakres", f"arkuszy {len(wzory.sheetnames)}: {', '.join(wzory.sheetnames)}")
    for nazwa in wzory.sheetnames:
        arkusz, w_wartosci = wzory[nazwa], wartosci[nazwa]
        if arkusz.sheet_state != "visible":
            r.dodaj("UWAGA", "ukryty-arkusz", f"arkusz {nazwa!r} jest ukryty")
        liczba_wzorow, bez_wartosci, bledy, liczby_ogolne = 0, 0, 0, 0
        for wiersz in arkusz.iter_rows():
            for komorka in wiersz:
                if komorka.data_type == "f":
                    liczba_wzorow += 1
                    wartosc = w_wartosci[komorka.coordinate].value
                    if wartosc is None:
                        bez_wartosci += 1
                    elif isinstance(wartosc, str) and wartosc.startswith("#"):
                        bledy += 1
                elif isinstance(komorka.value, (int, float)) and komorka.number_format == "General" \
                        and (isinstance(komorka.value, float) or abs(komorka.value) >= 1000):
                    liczby_ogolne += 1
        if bledy:
            r.dodaj("BŁĄD", "blad-formuly", f"{nazwa}: {bledy} komórek z błędem formuły (#DIV/0!, #REF!, #NAME?)")
        if bez_wartosci:
            r.dodaj("BŁĄD", "wzory-bez-wartosci", f"{nazwa}: {bez_wartosci} z {liczba_wzorow} formuł bez zapisanego "
                                                   f"wyniku: czytniki i pandas zobaczą puste; uruchom lo.py przelicz")
        if liczby_ogolne:
            r.dodaj("UWAGA", "format-ogolny", f"{nazwa}: {liczby_ogolne} liczb z formatem Ogólny "
                                               f"(tysiące, miejsca po przecinku): ustaw format liczby")
        if arkusz.page_setup.paperSize not in (None, 9):
            r.dodaj("UWAGA", "format-papieru", f"{nazwa}: kod papieru {arkusz.page_setup.paperSize} zamiast 9 (A4)")
        if arkusz.max_row > 12 and not arkusz.freeze_panes:
            r.dodaj("UWAGA", "brak-zamrozenia", f"{nazwa}: {arkusz.max_row} wierszy bez zamrożonego nagłówka")
        if not arkusz.print_title_rows and arkusz.max_row > 45:
            r.dodaj("UWAGA", "druk-nagłówek", f"{nazwa}: wydruk na wielu stronach bez powtarzanego nagłówka")
        if arkusz.page_setup.fitToWidth is None and not arkusz.sheet_properties.pageSetUpPr:
            r.dodaj("INFO", "druk-szerokosc", f"{nazwa}: brak dopasowania do szerokości strony")
        szerokosci = [arkusz.column_dimensions[k].width for k in arkusz.column_dimensions
                      if arkusz.column_dimensions[k].width]
        if arkusz.max_column > 2 and not szerokosci:
            r.dodaj("UWAGA", "szerokosci-kolumn", f"{nazwa}: domyślne szerokości kolumn (ryzyko ###)")
        if arkusz.merged_cells.ranges and arkusz.max_row > 12:
            r.dodaj("INFO", "scalone", f"{nazwa}: {len(arkusz.merged_cells.ranges)} scalonych zakresów "
                                       f"(utrudniają sortowanie i filtr)")
    for nazwa, definicja in wzory.defined_names.items():
        if "#REF!" in (definicja.attr_text or ""):
            r.dodaj("BŁĄD", "nazwa-uszkodzona", f"nazwa {nazwa} wskazuje #REF!")
    with zipfile.ZipFile(sciezka) as z:
        if any(n.startswith("xl/externalLinks/") for n in z.namelist()):
            r.dodaj("UWAGA", "zewnetrzne-powiazania", "skoroszyt ma powiązania z innymi plikami")


def kontrola_pptx(sciezka, r):
    from pptx import Presentation
    from pptx.util import Emu
    prez = Presentation(sciezka)
    szer, wys = prez.slide_width, prez.slide_height
    r.dodaj("INFO", "zakres", f"slajdów {len(prez.slides)}, układów {len(prez.slide_layouts)}, "
                              f"rozmiar {Emu(szer).inches:.2f} x {Emu(wys).inches:.2f} cala")
    for numer, slajd in enumerate(prez.slides, 1):
        tytul = slajd.shapes.title
        if tytul is None or not tytul.text_frame.text.strip():
            r.dodaj("BŁĄD", "slajd-bez-tytulu", f"slajd {numer} nie ma tytułu w polu tytułowym "
                                                 f"(nawigacja i czytniki ekranu)")
        wolne_pola = [k.name for k in slajd.placeholders if k.has_text_frame and not k.text_frame.text.strip()
                      and k.placeholder_format.type is not None and "NUMBER" not in str(k.placeholder_format.type)
                      and "FOOTER" not in str(k.placeholder_format.type) and "DATE" not in str(k.placeholder_format.type)]
        if wolne_pola:
            r.dodaj("BŁĄD", "puste-pole", f"slajd {numer}: puste pole zastępcze {wolne_pola[0]!r} (w pokazie niewidoczne, "
                                          f"w edytorze podpowiedź)")
        slowa = 0
        for ksztalt in slajd.shapes:
            if ksztalt.left is not None and (ksztalt.left < 0 or ksztalt.top < 0 or ksztalt.left + ksztalt.width > szer
                                             or ksztalt.top + ksztalt.height > wys):
                r.dodaj("BŁĄD", "poza-slajdem", f"slajd {numer}: kształt {ksztalt.name!r} wystaje poza slajd")
            if ksztalt.shape_type == 13:
                opis = ksztalt._element.xpath(".//p:cNvPr")[0].get("descr") or ""
                if not opis.strip():
                    r.dodaj("BŁĄD", "obraz-bez-opisu", f"slajd {numer}: obraz {ksztalt.name!r} bez tekstu alternatywnego")
            if ksztalt.has_text_frame:
                slowa += len(ksztalt.text_frame.text.split())
                for akapit in ksztalt.text_frame.paragraphs:
                    for przebieg in akapit.runs:
                        if przebieg.font.size is not None and przebieg.font.size.pt < 14 and przebieg.text.strip():
                            r.dodaj("UWAGA", "maly-krój", f"slajd {numer}: tekst {przebieg.font.size.pt:.0f} pt "
                                                           f"(poniżej 14 pt nie czytać z sali)")
                            break
        if slowa > 90:
            r.dodaj("UWAGA", "gesty-slajd", f"slajd {numer}: {slowa} słów; dzielisz na dwa slajdy albo skracasz")
        tekstowe = [k for k in slajd.shapes if k.has_text_frame and not k.is_placeholder and k.text_frame.text.strip()]
        if len(tekstowe) > 2:
            r.dodaj("UWAGA", "pola-tekstowe", f"slajd {numer}: {len(tekstowe)} luźnych pól tekstowych zamiast pól "
                                               f"układu (zmiana układu ich nie ruszy)")


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not argumenty:
        sys.exit(__doc__)
    sciezka = Path(argumenty[0])
    if not sciezka.exists():
        print(f"brak pliku: {sciezka}", file=sys.stderr)
        sys.exit(2)
    raport = Raport()
    funkcje = {".docx": kontrola_docx, ".xlsx": kontrola_xlsx, ".pptx": kontrola_pptx}
    if sciezka.suffix.lower() not in funkcje:
        print("obsługiwane formaty: DOCX, XLSX, PPTX", file=sys.stderr)
        sys.exit(2)
    funkcje[sciezka.suffix.lower()](str(sciezka), raport)
    if "--json" in sys.argv:
        print(json.dumps(raport.pozycje, ensure_ascii=False, indent=2))
    else:
        for p in raport.pozycje:
            print(f"{p['poziom']:6s} {p['kod']}: {p['opis']}")
        print(f"podsumowanie: błędów {raport.liczba('BŁĄD')}, uwag {raport.liczba('UWAGA')}")
    sys.exit(1 if raport.liczba("BŁĄD") else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/kontrola-struktury.py`
