# skill: python-tekst-pl
# danaco-id: danaco-id-0442
# program: python-tekst-pl
# plik: scripts/formy.py
"""Formy rzeczownika wygenerowane Morfeuszem 2 (odmiana przez przypadki i liczby).

Użycie: python-tekst-pl formy.py LEMAT [--przypadek nom|gen|dat|acc|inst|loc|voc]
Wyjście: wiersz FORMA<TAB>tag dla każdej formy rzeczownikowej (tag zaczyna się od subst). Opcja --przypadek zostawia tylko
formy, których tag zawiera dany przypadek. Gotową odmianę fraz robi program odmiana; ten skrypt odmienia pojedyncze słowo.
"""
import argparse
import sys

import morfeusz2

PRZYPADKI = ("nom", "gen", "dat", "acc", "inst", "loc", "voc")

parser = argparse.ArgumentParser(description="Formy rzeczownika")
parser.add_argument("lemat")
parser.add_argument("--przypadek", choices=PRZYPADKI)
opcje = parser.parse_args()

morfeusz = morfeusz2.Morfeusz()
widziane = set()
for forma in morfeusz.generate(opcje.lemat):
    tekst, tag = forma[0], forma[2]
    if not tag.startswith("subst"):
        continue
    przypadki_tagu = {przypadek for czesc in tag.split(":") for przypadek in czesc.split(".")}
    if opcje.przypadek and opcje.przypadek not in przypadki_tagu:
        continue
    wiersz = f"{tekst}\t{tag}"
    if wiersz not in widziane:
        widziane.add(wiersz)
        print(wiersz)

if not widziane:
    print(f"brak form rzeczownikowych dla: {opcje.lemat}", file=sys.stderr)
    sys.exit(1)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-tekst-pl` · danaco-id-0442 · plik `scripts/formy.py`
