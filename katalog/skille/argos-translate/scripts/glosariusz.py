# skill: argos-translate
# danaco-id: danaco-id-0374
# program: argos-translate
# plik: scripts/glosariusz.py
import re
import sys


def wczytaj_glosariusz(sciezka):
    wpisy = []
    with open(sciezka, encoding="utf-8") as plik:
        for numer, wiersz in enumerate(plik, start=1):
            wiersz = wiersz.rstrip("\n")
            if not wiersz.strip() or wiersz.startswith("#"):
                continue
            kolumny = wiersz.split("\t")
            if len(kolumny) != 2 or not all(kolumna.strip() for kolumna in kolumny):
                sys.exit(f"glosariusz, wiersz {numer}: oczekiwano rdzenia i terminu rozdzielonych tabulatorem")
            wpisy.append((kolumny[0].strip(), kolumny[1].strip()))
    return wpisy


def wczytaj_wiersze(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return plik.read().splitlines()


if len(sys.argv) != 4:
    sys.exit("użycie: glosariusz.py GLOSARIUSZ.tsv ZRODLO TLUMACZENIE (rdzeń polski, termin docelowy)")

glosariusz = wczytaj_glosariusz(sys.argv[1])
zrodlo = wczytaj_wiersze(sys.argv[2])
tlumaczenie = wczytaj_wiersze(sys.argv[3])
if len(zrodlo) != len(tlumaczenie):
    sys.exit(f"różna liczba wierszy: {len(zrodlo)} i {len(tlumaczenie)}")

naruszenia = 0
for numer, (wiersz_zrodla, wiersz_tlumaczenia) in enumerate(zip(zrodlo, tlumaczenie), start=1):
    for rdzen, termin in glosariusz:
        wystepuje_w_zrodle = re.search(r"\b" + re.escape(rdzen), wiersz_zrodla, re.IGNORECASE)
        if wystepuje_w_zrodle and termin.lower() not in wiersz_tlumaczenia.lower():
            naruszenia += 1
            print(f'BRAK TERMINU wiersz {numer}: "{termin}" (rdzeń "{rdzen}")')

print(f"wiersze: {len(zrodlo)}, naruszenia: {naruszenia}")
sys.exit(1 if naruszenia else 0)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `argos-translate` · danaco-id-0374 · plik `scripts/glosariusz.py`
