# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/skladlib.py
"""Wspólne funkcje składu dla skryptów paczki; importowane wewnątrz Scribusa przez sklad.sh.

Założenia: wszystkie wymiary w milimetrach, spad 3 mm, kolory CMYK w procentach, tekst
przez style akapitu i znaków (nigdy ręczne rozmiary na ramce), polska typografia i
dzielenie wyrazów, kontrola przepełnienia ramek przed eksportem.
"""
import os
import sys
import traceback

import scribus

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import typografia  # noqa: E402

KATALOG = os.environ.get("SKLAD_KATALOG", os.getcwd())
SPAD = 3.0
MM_NA_PT = 72 / 25.4

WYRAWNANIE = {"lewo": 0, "srodek": 1, "prawo": 2, "justowanie": 3}
_wyrownanie_stylu: dict = {}


def sciezka(p: str) -> str:
    return p if os.path.isabs(p) else os.path.join(KATALOG, p)


def nowy_dokument(szer: float, wys: float, margines=(10, 10, 10, 10), strony: int = 1, spad: float = SPAD,
                  rozkladowki: bool = False) -> None:
    """Dokument w mm: rozmiar strony po przycięciu, marginesy (lewy, prawy, górny, dolny), spad."""
    uklad = scribus.PAGE_2 if rozkladowki else scribus.PAGE_1
    scribus.newDocument((szer, wys), margines, scribus.PORTRAIT, 1,
                        scribus.UNIT_MILLIMETERS, uklad, 0, 1)
    scribus.setBleeds(spad, spad, spad, spad)
    for _ in range(strony - 1):
        scribus.newPage(-1)
    scribus.gotoPage(1)


def kolory(paleta: dict) -> None:
    """paleta: {"Nazwa": (C, M, Y, K)} w procentach 0-100."""
    for nazwa, (c, m, y, k) in paleta.items():
        scribus.defineColorCMYKFloat(nazwa, c, m, y, k)


def styl_znakow(nazwa: str, krój: str, pt: float, kolor: str = "Black", sledzenie: float = 0.0, cechy: str = "inherit") -> None:
    scribus.createCharStyle(name=nazwa, font=krój, fontsize=pt, features=cechy, fillcolor=kolor,
                            tracking=sledzenie, language="pl")


def styl_akapitu(nazwa: str, znaki: str, interlinia: float, wyrownanie: str = "lewo", przed: float = 0.0,
                 po: float = 0.0, wciecie: float = 0.0) -> None:
    """Interlinia stała w pt; odstępy akapitu w pt (przed, po); wcięcie pierwszego wiersza w pt."""
    _wyrownanie_stylu[nazwa] = WYRAWNANIE[wyrownanie]
    scribus.createParagraphStyle(name=nazwa, linespacingmode=0, linespacing=interlinia,
                                 alignment=WYRAWNANIE[wyrownanie], gapbefore=przed, gapafter=po,
                                 firstindent=wciecie, charstyle=znaki)


def ramka_tekstu(x: float, y: float, w: float, h: float, tekst: str, styl: str, nazwa: str | None = None,
                 dziel: bool = True, wdowa: bool = True, pionowo: str = "gora") -> str:
    """Ramka z tekstem po polskiej typografii; wewnętrzne odstępy 0, żeby krawędź tekstu leżała na siatce.

    Wysokość ramki: liczba wierszy x interlinia + ok. 1 mm zapasu, inaczej Scribus uzna tekst za przepełniony."""
    ramka = scribus.createText(x, y, w, h, nazwa) if nazwa else scribus.createText(x, y, w, h)
    scribus.setTextDistances(0, 0, 0, 0, ramka)
    scribus.setText(typografia.popraw(tekst, wdowa), ramka)
    scribus.setParagraphStyle(styl, ramka)
    scribus.setTextAlignment(_wyrownanie_stylu.get(styl, 0), ramka)
    scribus.setFirstLineOffset(scribus.FLOP_LINESPACING, ramka)
    scribus.setTextVerticalAlignment({"gora": 0, "srodek": 1, "dol": 2}[pionowo], ramka)
    if dziel:
        scribus.hyphenateText(ramka)
    return ramka


def ramka_akapitow(x: float, y: float, w: float, h: float, akapity: list, nazwa: str | None = None,
                   dziel: bool = False, pionowo: str = "gora") -> str:
    """Jedna ramka z kilkoma akapitami o różnych stylach: akapity = [(tekst, "StylAkapitu"), ...]."""
    ramka = scribus.createText(x, y, w, h, nazwa) if nazwa else scribus.createText(x, y, w, h)
    scribus.setTextDistances(0, 0, 0, 0, ramka)
    teksty = [typografia.popraw(a, wdowa=False) for a, _ in akapity]
    scribus.setText("\n".join(teksty), ramka)
    scribus.setFirstLineOffset(scribus.FLOP_LINESPACING, ramka)
    poczatek = 0
    for tekst, (_, styl) in zip(teksty, akapity):
        scribus.selectText(poczatek, max(len(tekst), 1), ramka)
        scribus.setParagraphStyle(styl, ramka)
        poczatek += len(tekst) + 1
    scribus.setTextVerticalAlignment({"gora": 0, "srodek": 1, "dol": 2}[pionowo], ramka)
    if dziel:
        scribus.hyphenateText(ramka)
    return ramka


def prostokat(x: float, y: float, w: float, h: float, kolor: str, obrys: str = "None", nazwa: str | None = None) -> str:
    r = scribus.createRect(x, y, w, h, nazwa) if nazwa else scribus.createRect(x, y, w, h)
    scribus.setFillColor(kolor, r)
    scribus.setLineColor(obrys, r)
    return r


def linia(x1: float, y1: float, x2: float, y2: float, kolor: str, grubosc_pt: float = 0.5) -> str:
    l = scribus.createLine(x1, y1, x2, y2)
    scribus.setLineColor(kolor, l)
    scribus.setLineWidth(grubosc_pt, l)
    return l


def obraz(x: float, y: float, w: float, h: float, plik: str, wypelnij: bool = True) -> str:
    """Ramka obrazu; wypelnij=True skaluje proporcjonalnie tak, by obraz pokrył ramkę (obcięcie ramką)."""
    r = scribus.createImage(x, y, w, h)
    p = sciezka(plik)
    if not os.path.isfile(p):
        raise FileNotFoundError(p)
    scribus.loadImage(p, r)
    scribus.setScaleImageToFrame(True, wypelnij is False, r)
    return r


def tlo_na_spad(szer: float, wys: float, kolor: str, x: float = 0, y: float = 0, w: float | None = None,
                h: float | None = None) -> str:
    """Prostokąt wystający o spad z każdej krawędzi strony; podaj x, y, w, h, by przyciąć tylko do wybranych."""
    lewo = -SPAD if x <= 0 else x
    gora = -SPAD if y <= 0 else y
    prawo = szer + SPAD if (w is None or x + w >= szer) else x + w
    dol = wys + SPAD if (h is None or y + h >= wys) else y + h
    return prostokat(lewo, gora, prawo - lewo, dol - gora, kolor)


def dopasuj_rozmiar(ramka: str, max_pt: float, min_pt: float = 6.0, krok: float = 1.0,
                    interlinia: float | None = None, wiersze: int | None = None) -> float:
    """Największy rozmiar znaków (pt) z przedziału, przy którym tekst mieści się w ramce.

    Do tytułów o zmiennej długości: ramka ma stałą szerokość i wysokość, krój rośnie do granicy.
    interlinia: krotność rozmiaru (np. 0,9) ustawiana razem z rozmiarem.
    wiersze: oczekiwana liczba wierszy; gdy tytuł ma łamania wymuszone znakiem nowej linii, podanie jej
    zapobiega łamaniu wyrazu w środku (Scribus łamie wtedy po znakach i nie zgłasza przepełnienia)."""
    rozmiar = max_pt
    while rozmiar > min_pt:
        scribus.setFontSize(rozmiar, ramka)
        if interlinia:
            scribus.setLineSpacing(rozmiar * interlinia, ramka)
        if not scribus.textOverflows(ramka) and (wiersze is None or scribus.getTextLines(ramka) <= wiersze):
            return rozmiar
        rozmiar -= krok
    scribus.setFontSize(min_pt, ramka)
    if interlinia:
        scribus.setLineSpacing(min_pt * interlinia, ramka)
    return min_pt


def przepelnienia() -> list:
    """Nazwy ramek tekstu, których treść nie mieści się w ramce (we wszystkich stronach)."""
    zle = []
    for nr in range(1, scribus.pageCount() + 1):
        scribus.gotoPage(nr)
        for pozycja in scribus.getPageItems():
            nazwa, typ = pozycja[0], pozycja[1]
            if typ == 4 and scribus.textOverflows(nazwa):
                zle.append("strona %d: %s (%s…)" % (nr, nazwa, scribus.getAllText(nazwa)[:20].replace("\n", " ")))
    scribus.gotoPage(1)
    return zle


def eksport(plik: str, wersja: str = "x4", znaczniki: bool = True, dpi: int = 300, jakosc: int = 1) -> None:
    """Eksport PDF. wersja: "x3" (PDF/X-3, profil ISO Coated v2 300%), "x4" (PDF/X-4), "x1a" (PDF/X-1a)."""
    zle = przepelnienia()
    if zle:
        raise RuntimeError("tekst wychodzi poza ramkę: " + "; ".join(zle))
    kod = {"x4": 10, "x1a": 11, "x3": 12}[wersja]
    pdf = scribus.PDFfile()
    pdf.file = sciezka(plik)
    pdf.version = kod
    pdf.resolution = dpi
    pdf.quality = jakosc
    pdf.compress = True
    pdf.compressmtd = 0
    pdf.downsample = 0
    pdf.useDocBleeds = True
    pdf.cropMarks = znaczniki
    pdf.bleedMarks = False
    pdf.registrationMarks = False
    pdf.colorMarks = False
    pdf.docInfoMarks = False
    pdf.markOffset = SPAD + 0.5 if znaczniki else 0
    pdf.markLength = 4
    pdf.embedPDF = False
    pdf.outdst = 1
    pdf.save()


def uruchom(funkcja, *argumenty) -> None:
    """Wywołanie z zapisem wyjątku do sklad-blad.txt (sklad.sh zwraca wtedy kod 1)."""
    try:
        funkcja(*argumenty)
    except Exception:
        with open(os.path.join(KATALOG, "sklad-blad.txt"), "w", encoding="utf-8") as plik:
            plik.write(traceback.format_exc())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/skladlib.py`
