# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/plakat.py
"""Plakat A3 lub A2: tytuł jako rozmiar graficzny, jedna kolumna informacji na siatce 12 kolumn.

Uruchom przez sklad.sh: plakat.py dane.json wynik.pdf [x4|x3|x1a] [a3|a2]
Klucze dane.json: tytul (wiersze oddzielone \\n), podtytul, termin, miejsce, szczegoly (lista akapitów),
adres_www, kolor_tla, kolor_tytulu, kolor_akcentu (CMYK w procentach), obraz (opcjonalnie, plik).
Spad 5 mm dla formatu A2 i większych, 3 mm dla A3.
"""
import json
import sys

import scribus
import skladlib as s

FORMATY = {"a3": (297.0, 420.0, 3.0), "a2": (420.0, 594.0, 5.0)}
KROJ_TYTULU = "Bricolage Grotesque 96pt ExtraBold"
KROJ_TEKSTU = "Inter Regular"
KROJ_MOCNY = "Inter SemiBold"


def sklad(dane_json: str, wynik: str, wersja: str = "x4", format_: str = "a3") -> None:
    d = json.load(open(s.sciezka(dane_json), encoding="utf-8"))
    szer, wys, spad = FORMATY[format_]
    s.SPAD = spad
    m = szer * 0.06
    s.nowy_dokument(szer, wys, (m, m, m, m), spad=spad)
    s.kolory({"Tlo": d["kolor_tla"], "Tytul": d["kolor_tytulu"], "Akcent": d["kolor_akcentu"]})
    k = szer / 297.0

    s.tlo_na_spad(szer, wys, "Tlo")
    if d.get("obraz"):
        s.obraz(0, wys * 0.42, szer, wys * 0.28, d["obraz"])

    s.styl_znakow("Tytul", KROJ_TYTULU, 120, "Tytul", sledzenie=-1.5)
    s.styl_akapitu("Tytul", "Tytul", 108)
    pole_tytulu = wys * 0.58 - m
    tytul = s.ramka_tekstu(m, m, szer - 2 * m, pole_tytulu, d["tytul"], "Tytul", dziel=False, wdowa=False)
    s.dopasuj_rozmiar(tytul, 500, 20, 2, interlinia=0.9, wiersze=d["tytul"].count("\n") + 1)

    s.linia(m, wys * 0.66, szer - m, wys * 0.66, "Akcent", 6 * k)

    s.styl_znakow("Podtytul", KROJ_MOCNY, 26 * k, "Akcent")
    s.styl_akapitu("Podtytul", "Podtytul", 31 * k)
    s.ramka_tekstu(m, wys * 0.68, (szer - 2 * m) / 12 * 5.6, 24 * k, d["podtytul"], "Podtytul", dziel=False)

    s.styl_znakow("Termin", KROJ_TYTULU, 36 * k, "Tytul")
    s.styl_akapitu("Termin", "Termin", 40 * k)
    s.ramka_tekstu(m, wys * 0.80, szer - 2 * m, 36 * k, d["termin"] + "\n" + d["miejsce"], "Termin",
                   dziel=False, wdowa=False)

    kolumna = (szer - 2 * m) / 12
    s.styl_znakow("Szczegoly", KROJ_TEKSTU, 14 * k, "Tytul")
    s.styl_akapitu("Szczegoly", "Szczegoly", 18 * k, po=6 * k)
    s.ramka_akapitow(m + kolumna * 7, wys * 0.68, kolumna * 5, wys * 0.11,
                     [(a, "Szczegoly") for a in d["szczegoly"]])

    s.styl_znakow("Adres", KROJ_MOCNY, 13 * k, "Akcent", sledzenie=0.4)
    s.styl_akapitu("Adres", "Adres", 16 * k)
    s.ramka_tekstu(m, wys - m - 8 * k, szer - 2 * m, 8 * k, d["adres_www"], "Adres", dziel=False,
                   wdowa=False, pionowo="dol")
    s.eksport(wynik, wersja)
    scribus.closeDoc()


s.uruchom(sklad, *sys.argv[1:])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/plakat.py`
