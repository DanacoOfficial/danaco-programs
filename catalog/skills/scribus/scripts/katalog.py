# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/katalog.py
"""Katalog produktowy A5 z danych: okładka, strony produktów (obraz, nazwa, opis, cena), stopka z numerem.

Uruchom przez sklad.sh: katalog.py produkty.json wynik.pdf [x4|x3|x1a]
Klucze produkty.json: tytul, podtytul, kolor_tla, kolor_tytulu, kolor_akcentu, kolor_tekstu (CMYK w procentach),
produkty (lista obiektów: nazwa, numer, opis, cena, obraz). Liczba stron zaokrąglana w górę do wielokrotności 4
(arkusz drukarski); strony dopełniające zostają puste z numerem.
Produkt bez pliku obrazu przerywa skład: nie wstawiamy zamienników.
"""
import json
import sys

import scribus
import skladlib as s

SZER, WYS, M = 148.0, 210.0, 14.0
KROJ_TYTULU = "Bricolage Grotesque 96pt ExtraBold"
KROJ_TEKSTU = "Inter Regular"
KROJ_MOCNY = "Inter SemiBold"


def sklad(dane_json: str, wynik: str, wersja: str = "x4") -> None:
    d = json.load(open(s.sciezka(dane_json), encoding="utf-8"))
    produkty = d["produkty"]
    stron = 1 + len(produkty)
    stron += (-stron) % 4
    s.nowy_dokument(SZER, WYS, (M, M, M, M), strony=stron)
    s.kolory({"Tlo": d["kolor_tla"], "Tytul": d["kolor_tytulu"], "Akcent": d["kolor_akcentu"],
              "Tekst": d["kolor_tekstu"], "Papier": (0, 0, 0, 0), "Szary": (0, 0, 0, 55)})

    s.styl_znakow("Okladka", KROJ_TYTULU, 54, "Tytul", sledzenie=-0.8)
    s.styl_akapitu("Okladka", "Okladka", 50)
    s.styl_znakow("Podtytul", KROJ_MOCNY, 12, "Akcent")
    s.styl_akapitu("Podtytul", "Podtytul", 16)
    s.styl_znakow("Nazwa", KROJ_TYTULU, 26, "Tekst", sledzenie=-0.3)
    s.styl_akapitu("Nazwa", "Nazwa", 27, po=4)
    s.styl_znakow("Numer", KROJ_MOCNY, 7.5, "Akcent", sledzenie=0.8)
    s.styl_akapitu("Numer", "Numer", 10)
    s.styl_znakow("Opis", KROJ_TEKSTU, 9, "Tekst")
    s.styl_akapitu("Opis", "Opis", 13.5)
    s.styl_znakow("Cena", KROJ_MOCNY, 14, "Tekst")
    s.styl_akapitu("Cena", "Cena", 18)
    s.styl_znakow("Stopka", KROJ_TEKSTU, 7.5, "Szary")
    s.styl_akapitu("Stopka", "Stopka", 10)
    s.styl_akapitu("StopkaPrawa", "Stopka", 10, wyrownanie="prawo")

    scribus.gotoPage(1)
    s.tlo_na_spad(SZER, WYS, "Tlo")
    tytul = s.ramka_tekstu(M, M, SZER - 2 * M, 120, d["tytul"], "Okladka", dziel=False, wdowa=False)
    s.dopasuj_rozmiar(tytul, 90, 24, 2, interlinia=0.92, wiersze=d["tytul"].count("\n") + 1)
    s.prostokat(M, WYS - 46, 22, 1.6, "Akcent")
    s.ramka_tekstu(M, WYS - 40, SZER - 2 * M, 26, d["podtytul"], "Podtytul", dziel=False)

    for nr, p in enumerate(produkty, start=2):
        scribus.gotoPage(nr)
        s.tlo_na_spad(SZER, WYS, "Papier")
        s.obraz(-s.SPAD, -s.SPAD, SZER + 2 * s.SPAD, 120 + s.SPAD, p["obraz"])
        s.ramka_tekstu(M, 128, SZER - 2 * M, 5, p["numer"].upper(), "Numer", dziel=False, wdowa=False)
        s.ramka_tekstu(M, 134, SZER - 2 * M, 12, p["nazwa"], "Nazwa", dziel=False, wdowa=False)
        s.ramka_tekstu(M, 149, SZER - 2 * M - 40, 36, p["opis"], "Opis", dziel=True)
        s.ramka_tekstu(SZER - M - 36, 149, 36, 8, p["cena"], "Cena", dziel=False, wdowa=False)

    for nr in range(2, stron + 1):
        scribus.gotoPage(nr)
        stopka = d["tytul"].replace("\n", " ")
        styl = "StopkaPrawa" if nr % 2 == 1 else "Stopka"
        tekst = ("%d   %s" % (nr, stopka)) if nr % 2 == 0 else ("%s   %d" % (stopka, nr))
        s.ramka_tekstu(M, WYS - M + 2, SZER - 2 * M, 5, tekst, styl, dziel=False, wdowa=False)
    s.eksport(wynik, wersja)
    scribus.closeDoc()


s.uruchom(sklad, *sys.argv[1:])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/katalog.py`
