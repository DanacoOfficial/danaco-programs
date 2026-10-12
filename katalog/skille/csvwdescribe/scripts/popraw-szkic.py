#!/usr/bin/env python3
# skill: csvwdescribe
# danaco-id: danaco-id-0123
# program: csvwdescribe
# plik: scripts/popraw-szkic.py
"""Dopracowuje szkic z csvwdescribe do postaci używanej przez pozostałe narzędzia csvw.

Użycie: popraw-szkic.py SZKIC.json WYNIK.json [--typ TABELA.KOLUMNA=TYP ...]
        [--klucz TABELA=KOLUMNA ...] [--obcy TABELA.KOLUMNA=TABELA_DOCELOWA.KOLUMNA ...] [--wymagana TABELA.KOLUMNA ...] [--tytul TEKST] [--opis TEKST]

Czynności: usuwa dc:conformsTo i dc:replaces, dopisuje sekcję dialect tabelom, które jej nie mają,
zmienia typy kolumn, ustawia klucz główny, klucze obce i pole required, ustawia dc:title i dc:description grupy.
Nazwa TABELA to url tabeli (np. klienci.csv).
"""
import argparse
import json
import sys


def znajdz_tabele(grupa, url):
    for tabela in grupa["tables"]:
        if tabela["url"] == url:
            return tabela
    sys.exit(f"brak tabeli {url}; dostępne: {', '.join(t['url'] for t in grupa['tables'])}")


def znajdz_kolumne(tabela, nazwa):
    for kolumna in tabela["tableSchema"]["columns"]:
        if kolumna["name"] == nazwa:
            return kolumna
    sys.exit(f"brak kolumny {nazwa} w {tabela['url']}")


def rozdziel(zapis, znak):
    lewa, _, prawa = zapis.partition(znak)
    if not prawa:
        sys.exit(f"zapis {zapis!r} musi mieć postać LEWA{znak}PRAWA")
    return lewa, prawa


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("szkic")
    parser.add_argument("wynik")
    parser.add_argument("--typ", action="append", default=[], metavar="TABELA.KOLUMNA=TYP")
    parser.add_argument("--klucz", action="append", default=[], metavar="TABELA=KOLUMNA")
    parser.add_argument("--obcy", action="append", default=[], metavar="TABELA.KOLUMNA=TABELA.KOLUMNA")
    parser.add_argument("--wymagana", action="append", default=[], metavar="TABELA.KOLUMNA")
    parser.add_argument("--tytul")
    parser.add_argument("--opis")
    argumenty = parser.parse_args()
    with open(argumenty.szkic, encoding="utf-8") as plik:
        grupa = json.load(plik)
    grupa.pop("dc:conformsTo", None)
    grupa.pop("dc:replaces", None)
    for tabela in grupa["tables"]:
        tabela.setdefault("dialect", {"delimiter": ",", "header": True})
    for zapis in argumenty.typ:
        adres, typ = rozdziel(zapis, "=")
        url, kolumna = adres.rsplit(".", 1)
        znajdz_kolumne(znajdz_tabele(grupa, url), kolumna)["datatype"] = typ
    for zapis in argumenty.klucz:
        url, kolumna = rozdziel(zapis, "=")
        znajdz_tabele(grupa, url)["tableSchema"]["primaryKey"] = kolumna
    for zapis in argumenty.obcy:
        zrodlo, cel = rozdziel(zapis, "=")
        url, kolumna = zrodlo.rsplit(".", 1)
        url_celu, kolumna_celu = cel.rsplit(".", 1)
        znajdz_kolumne(znajdz_tabele(grupa, url), kolumna)
        znajdz_kolumne(znajdz_tabele(grupa, url_celu), kolumna_celu)
        znajdz_tabele(grupa, url)["tableSchema"].setdefault("foreignKeys", []).append(
            {"columnReference": kolumna, "reference": {"resource": url_celu, "columnReference": kolumna_celu}})
    for zapis in argumenty.wymagana:
        url, kolumna = zapis.rsplit(".", 1)
        znajdz_kolumne(znajdz_tabele(grupa, url), kolumna)["required"] = True
    if argumenty.tytul:
        grupa["dc:title"] = argumenty.tytul
    if argumenty.opis:
        grupa["dc:description"] = argumenty.opis
    with open(argumenty.wynik, "w", encoding="utf-8") as plik:
        json.dump(grupa, plik, ensure_ascii=False, indent=2)
        plik.write("\n")
    print(f"zapisano {argumenty.wynik}: tabel {len(grupa['tables'])}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csvwdescribe` · danaco-id-0123 · plik `scripts/popraw-szkic.py`
