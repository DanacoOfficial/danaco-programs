# skill: copy-ton
# danaco-id: danaco-id-0386
# program: copy-ton
# plik: scripts/przygotuj-prototypy.py
import argparse
import json
import sys

PLIK_WZORCOW = "/danaco-nexus/danaco-programs/content/warsztat-copy/dane/reguly/ton-prototypy.json"
MIN_ZDAN = 6
LICZBA_TONOW_KONTRASTOWYCH = 4


def wczytaj_zdania(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        zdania = [wiersz.strip() for wiersz in plik if wiersz.strip()]
    if len(zdania) < MIN_ZDAN:
        sys.exit(f"BŁĄD: potrzeba co najmniej {MIN_ZDAN} zdań marki, jest {len(zdania)}")
    return zdania


def wczytaj_wzorce():
    with open(PLIK_WZORCOW, encoding="utf-8") as plik:
        return json.load(plik)


def main():
    parser = argparse.ArgumentParser(description="Tworzy plik wzorców tonu: ton marki i tony kontrastowe z pliku programu")
    parser.add_argument("zdania", help="plik UTF-8 ze zdaniami marki, jedno w wierszu")
    parser.add_argument("nazwa", help="nazwa tonu marki, np. aroma-marka")
    parser.add_argument("wyjscie", help="plik JSON do zapisania")
    argumenty = parser.parse_args()
    marka = wczytaj_zdania(argumenty.zdania)
    wzorce = wczytaj_wzorce()
    if argumenty.nazwa in wzorce:
        sys.exit(f"BŁĄD: nazwa {argumenty.nazwa} jest już nazwą tonu wzorcowego")
    wynik = {argumenty.nazwa: marka}
    for nazwa_tonu in list(wzorce)[:LICZBA_TONOW_KONTRASTOWYCH]:
        wynik[nazwa_tonu] = wzorce[nazwa_tonu]
    with open(argumenty.wyjscie, "w", encoding="utf-8") as plik:
        json.dump(wynik, plik, ensure_ascii=False, indent=2)
    print(f"zapisano {argumenty.wyjscie}: ton marki {argumenty.nazwa} ({len(marka)} zdań) i {len(wynik) - 1} tony kontrastowe")


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `copy-ton` · danaco-id-0386 · plik `scripts/przygotuj-prototypy.py`
