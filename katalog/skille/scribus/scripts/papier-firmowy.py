# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/papier-firmowy.py
"""Papier firmowy A4 z pismem wg układu DIN 5008 forma B: pole adresowe pod okno koperty DL, znaczniki
składania (105 i 210 mm), znacznik dziurkowania (148,5 mm), stopka z danymi firmy.

Uruchom przez sklad.sh: papier-firmowy.py dane.json wynik.pdf [x4|x3|x1a]
Klucze dane.json: firma, litera, nadawca (jeden wiersz nad adresem), adresat (lista wierszy), miejscowosc_data,
temat, tresc (lista akapitów), podpis, stopka (lista kolumn, każda to lista wierszy), kolor_znaku, kolor_tekstu.
Pierwsza strona z pełnym nagłówkiem; wynik to jedna strona wzorcowa wypełniona treścią listu.
"""
import json
import sys

import scribus
import skladlib as s

SZER, WYS = 210.0, 297.0
LEWY, PRAWY = 25.0, 20.0
KROJ_ZNAKU = "Bricolage Grotesque 96pt ExtraBold"
KROJ_TEKSTU = "Inter Regular"
KROJ_MOCNY = "Inter SemiBold"


def sklad(dane_json: str, wynik: str, wersja: str = "x4") -> None:
    d = json.load(open(s.sciezka(dane_json), encoding="utf-8"))
    s.nowy_dokument(SZER, WYS, (LEWY, PRAWY, 20, 25))
    s.kolory({"Znak": d["kolor_znaku"], "Tekst": d["kolor_tekstu"], "Papier": (0, 0, 0, 0),
              "Szary": (0, 0, 0, 50)})

    s.tlo_na_spad(SZER, WYS, "Papier")
    s.styl_znakow("Znak", KROJ_ZNAKU, 30, "Znak")
    s.styl_akapitu("Znak", "Znak", 28)
    s.ramka_tekstu(LEWY, 14, 70, 14, d["firma"], "Znak", dziel=False, wdowa=False)

    s.styl_znakow("Nadawca", KROJ_TEKSTU, 6.5, "Szary")
    s.styl_akapitu("Nadawca", "Nadawca", 8)
    s.ramka_tekstu(LEWY, 47, 85, 4, d["nadawca"], "Nadawca", dziel=False, wdowa=False, pionowo="dol")
    s.linia(LEWY, 51.5, LEWY + 85, 51.5, "Szary", 0.25)

    s.styl_znakow("Adres", KROJ_TEKSTU, 10, "Tekst")
    s.styl_akapitu("Adres", "Adres", 13)
    s.ramka_tekstu(LEWY, 53, 85, 27, "\n".join(d["adresat"]), "Adres", dziel=False, wdowa=False)

    s.styl_znakow("Data", KROJ_TEKSTU, 10, "Tekst")
    s.styl_akapitu("Data", "Data", 13, wyrownanie="prawo")
    s.ramka_tekstu(SZER - PRAWY - 80, 53, 80, 6, d["miejscowosc_data"], "Data", dziel=False, wdowa=False)

    s.styl_znakow("Temat", KROJ_MOCNY, 11, "Tekst")
    s.styl_akapitu("Temat", "Temat", 15, po=8)
    s.ramka_tekstu(LEWY, 90, SZER - LEWY - PRAWY, 12, d["temat"], "Temat", dziel=False, wdowa=False)

    s.styl_znakow("Tresc", KROJ_TEKSTU, 10, "Tekst")
    s.styl_akapitu("Tresc", "Tresc", 14.5, wyrownanie="lewo", po=7)
    akapity = list(d["tresc"]) + [d["podpis"]]
    s.ramka_akapitow(LEWY, 103, SZER - LEWY - PRAWY, 150, [(a, "Tresc") for a in akapity], dziel=True)

    s.styl_znakow("Stopka", KROJ_TEKSTU, 7, "Szary")
    s.styl_akapitu("Stopka", "Stopka", 9)
    kolumn = len(d["stopka"])
    szerokosc = (SZER - LEWY - PRAWY) / kolumn
    s.linia(LEWY, WYS - 22, SZER - PRAWY, WYS - 22, "Szary", 0.25)
    for i, wiersze in enumerate(d["stopka"]):
        s.ramka_tekstu(LEWY + i * szerokosc, WYS - 20, szerokosc - 4, 14, "\n".join(wiersze), "Stopka",
                       dziel=False, wdowa=False)

    for y, dlugosc in ((105, 5), (210, 5), (148.5, 8)):
        s.linia(0, y, dlugosc, y, "Szary", 0.25)
    s.eksport(wynik, wersja, znaczniki=True)
    scribus.closeDoc()


s.uruchom(sklad, *sys.argv[1:])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/papier-firmowy.py`
