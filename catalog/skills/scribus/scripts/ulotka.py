# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/ulotka.py
"""Ulotka A5 (148 x 210 mm), dwie strony: awers z hasłem i obrazem, rewers z treścią w dwóch kolumnach.

Uruchom przez sklad.sh: ulotka.py dane.json wynik.pdf [x4|x3|x1a]
Klucze dane.json: haslo, lead, akapity (lista), punkty (lista), kontakt (lista wierszy), cena_lub_oferta,
kolor_tla, kolor_hasla, kolor_akcentu, kolor_tekstu (CMYK w procentach), obraz (plik, min. 1750 px szerokości
dla pełnej szerokości strony ze spadem).
"""
import json
import sys

import scribus
import skladlib as s

SZER, WYS, M = 148.0, 210.0, 12.0
KROJ_HASLA = "Bricolage Grotesque 96pt ExtraBold"
KROJ_TEKSTU = "Inter Regular"
KROJ_MOCNY = "Inter SemiBold"


def sklad(dane_json: str, wynik: str, wersja: str = "x4") -> None:
    d = json.load(open(s.sciezka(dane_json), encoding="utf-8"))
    s.nowy_dokument(SZER, WYS, (M, M, M, M), strony=2)
    s.kolory({"Tlo": d["kolor_tla"], "Haslo": d["kolor_hasla"], "Akcent": d["kolor_akcentu"],
              "Tekst": d["kolor_tekstu"], "Papier": (0, 0, 0, 0)})

    scribus.gotoPage(1)
    s.tlo_na_spad(SZER, WYS, "Tlo")
    if d.get("obraz"):
        s.obraz(-s.SPAD, WYS * 0.50, SZER + 2 * s.SPAD, WYS * 0.50 + s.SPAD, d["obraz"])
    s.styl_znakow("Haslo", KROJ_HASLA, 60, "Haslo", sledzenie=-0.8)
    s.styl_akapitu("Haslo", "Haslo", 54)
    haslo = s.ramka_tekstu(M, M, SZER - 2 * M, WYS * 0.40, d["haslo"], "Haslo", dziel=False, wdowa=False)
    s.dopasuj_rozmiar(haslo, 120, 24, 2, interlinia=0.92, wiersze=d["haslo"].count("\n") + 1)
    s.prostokat(M, WYS * 0.46, 22, 1.6, "Akcent")

    scribus.gotoPage(2)
    s.tlo_na_spad(SZER, WYS, "Papier")
    s.styl_znakow("Lead", KROJ_MOCNY, 15, "Tekst")
    s.styl_akapitu("Lead", "Lead", 20)
    s.styl_znakow("Tresc", KROJ_TEKSTU, 10, "Tekst")
    s.styl_akapitu("Tresc", "Tresc", 14.5, wyrownanie="lewo", po=6)
    s.styl_znakow("Punkt", KROJ_MOCNY, 10.5, "Tekst")
    s.styl_akapitu("Punkt", "Punkt", 15, po=6)
    s.ramka_tekstu(M, M, SZER - 2 * M, 34, d["lead"], "Lead", dziel=False)

    kolumna = (SZER - 2 * M - 8) / 2
    s.ramka_akapitow(M, M + 40, kolumna, 110, [(a, "Tresc") for a in d["akapity"]], dziel=True)
    s.linia(M + kolumna + 4, M + 40, M + kolumna + 4, M + 40 + 110, "Akcent", 0.75)
    s.ramka_akapitow(M + kolumna + 8, M + 40, kolumna, 110, [(p, "Punkt") for p in d["punkty"]])

    s.prostokat(-s.SPAD, WYS - 40, SZER + 2 * s.SPAD, 40 + s.SPAD, "Tlo")
    s.styl_znakow("Oferta", KROJ_HASLA, 20, "Akcent")
    s.styl_akapitu("Oferta", "Oferta", 22)
    s.ramka_tekstu(M, WYS - 34, 70, 20, d["cena_lub_oferta"], "Oferta", dziel=False, wdowa=False)
    s.styl_znakow("Kontakt", KROJ_TEKSTU, 8.5, "Haslo")
    s.styl_akapitu("Kontakt", "Kontakt", 12, wyrownanie="prawo")
    s.ramka_tekstu(SZER - M - 60, WYS - 34, 60, 22, "\n".join(d["kontakt"]), "Kontakt", dziel=False, wdowa=False)
    s.eksport(wynik, wersja)
    scribus.closeDoc()


s.uruchom(sklad, *sys.argv[1:])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/ulotka.py`
