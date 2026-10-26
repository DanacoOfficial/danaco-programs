#!/usr/bin/env python3
# skill: gsc · danaco-id: danaco-id-1082 · program: gsc · plik: scripts/dane-proba.py
"""Zapisuje próbny eksport Search Console (wymiary query,page) w formacie `gsc raport -o`, do ćwiczeń i testów analizy.

Użycie: dane-proba.py [plik.csv] [--poprzedni]   (--poprzedni: okres wcześniejszy do porównania okresów)
"""
import argparse
import csv

WIERSZE = [
    ("ekspres do kawy", "/ekspresy", 60, 4000, 3.2),
    ("ekspres do kawy", "/blog/jak-wybrac-ekspres", 12, 900, 8.5),
    ("ekspres ciśnieniowy", "/ekspresy", 170, 2000, 2.9),
    ("kawa mielona", "/kawa", 220, 2700, 3.1),
    ("kawa ziarnista", "/kawa", 150, 2600, 2.1),
    ("młynek do kawy", "/mlynki", 18, 1500, 9.4),
    ("kawa i spółka", "/", 400, 900, 1.1),
    ("kawa i spółka sklep", "/", 120, 300, 1.0),
    ("jak parzyć kawę", "/blog/parzenie", 25, 3100, 12.6),
    ("drip kawa", "/blog/parzenie", 4, 700, 15.3),
    ("kawa bezkofeinowa", "/kawa", 8, 450, 6.8),
    ("filtr do ekspresu", "/akcesoria", 3, 380, 18.9),
]
# Okres wcześniejszy: fraza „młynek do kawy” była wyżej, „kawa mielona” niżej.
ZMIANY_PRZED = {("młynek do kawy", "/mlynki"): (70, 1600, 4.1), ("kawa mielona", "/kawa"): (90, 2500, 5.8)}

a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
a.add_argument("plik", nargs="?", default="gsc-proba.csv")
a.add_argument("--poprzedni", action="store_true", help="zapisz okres wcześniejszy")
o = a.parse_args()
with open(o.plik, "w", newline="", encoding="utf-8") as plik:
    zapis = csv.writer(plik)
    zapis.writerow(["query", "page", "clicks", "impressions", "ctr", "position"])
    for fraza, strona, klik, wysw, poz in WIERSZE:
        if o.poprzedni:
            klik, wysw, poz = ZMIANY_PRZED.get((fraza, strona), (klik, wysw, poz))
        zapis.writerow([fraza, strona, klik, wysw, round(klik / wysw, 4), poz])
print(f"zapisano: {o.plik} ({len(WIERSZE)} wierszy)")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gsc` · danaco-id-1082 · plik `scripts/dane-proba.py`
