# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/wizytowka.py
"""Wizytówka 90 x 50 mm, dwie strony (awers: znak-litera przycięta krawędzią, rewers: dane na siatce).

Uruchom przez sklad.sh: wizytowka.py dane.json wynik.pdf [x4|x3|x1a]
Plik dane.json: patrz references/przyklad-wizytowka.md (klucze: firma, litera, osoba, funkcja, telefon,
email, www, adres, kolor_tla, kolor_znaku, kolor_tekstu; kolory jako [C, M, Y, K] w procentach).
"""
import json
import sys

import scribus
import skladlib as s

SZER, WYS, M = 90.0, 50.0, 6.0
KROJ_ZNAKU = "Bricolage Grotesque 96pt ExtraBold"
KROJ_TEKSTU = "Inter Regular"
KROJ_MOCNY = "Inter SemiBold"


def sklad(dane_json: str, wynik: str, wersja: str = "x4") -> None:
    d = json.load(open(s.sciezka(dane_json), encoding="utf-8"))
    s.nowy_dokument(SZER, WYS, (M, M, M, M), strony=2)
    s.kolory({"Tlo": d["kolor_tla"], "Znak": d["kolor_znaku"], "Tekst": d["kolor_tekstu"],
              "Papier": (0, 0, 0, 0)})
    s.styl_znakow("Firma", KROJ_MOCNY, 7, "Tekst", sledzenie=0.6)
    s.styl_znakow("Osoba", KROJ_MOCNY, 10, "Tekst")
    s.styl_znakow("Funkcja", KROJ_TEKSTU, 7.5, "Tekst")
    s.styl_znakow("Kontakt", KROJ_TEKSTU, 7.5, "Tekst")
    s.styl_znakow("Haslo", KROJ_TEKSTU, 7, "Znak")
    s.styl_akapitu("Firma", "Firma", 8.5)
    s.styl_akapitu("Osoba", "Osoba", 12.5)
    s.styl_akapitu("Funkcja", "Funkcja", 10)
    s.styl_akapitu("Kontakt", "Kontakt", 10.5)
    s.styl_akapitu("Haslo", "Haslo", 9)

    # Awers: kolor na spad i litera 3x wyższa niż strona, ścięta krawędzią cięcia
    scribus.gotoPage(1)
    s.tlo_na_spad(SZER, WYS, "Tlo")
    s.styl_znakow("Litera", KROJ_ZNAKU, 230, "Znak")
    s.styl_akapitu("Litera", "Litera", 200)
    litera = s.ramka_tekstu(d.get("litera_x", 34), d.get("litera_y", -12), 80, 100, d["litera"], "Litera",
                            dziel=False, wdowa=False)
    scribus.setTextDistances(0, 0, 0, 0, litera)
    x_litery = d.get("litera_x", 34)
    s.ramka_tekstu(M, WYS - M - 9, x_litery + 4 - M, 9, d["firma"].upper(), "Firma", dziel=False,
                   wdowa=False, pionowo="dol")

    # Rewers: papier, kolumna danych przy lewym marginesie, firma w prawym dolnym rogu
    scribus.gotoPage(2)
    s.tlo_na_spad(SZER, WYS, "Papier")
    s.ramka_akapitow(M, M, 55, 12, [(d["osoba"], "Osoba"), (d["funkcja"], "Funkcja")])
    kontakt = "\n".join([d["telefon"], d["email"], d["www"], d["adres"]])
    s.ramka_tekstu(M, WYS - M - 21, 55, 21, kontakt, "Kontakt", dziel=False, wdowa=False, pionowo="dol")
    s.styl_znakow("Mala", KROJ_ZNAKU, 26, "Tlo")
    s.styl_akapitu("Mala", "Mala", 24, wyrownanie="prawo")
    s.ramka_tekstu(SZER - M - 14, M - 1.5, 14, 11, d["litera"], "Mala", dziel=False, wdowa=False)
    s.eksport(wynik, wersja)
    scribus.closeDoc()


s.uruchom(sklad, *sys.argv[1:])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/wizytowka.py`
