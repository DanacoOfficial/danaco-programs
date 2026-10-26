# skill: python-tekst-pl
# danaco-id: danaco-id-0442
# program: python-tekst-pl
# plik: scripts/lematy.py
"""Lematy słów Morfeuszem 2 (wszystkie interpretacje, bez dopisku po dwukropku).

Użycie: python-tekst-pl lematy.py [SLOWO...]. Bez argumentów czyta słowa ze standardowego wejścia (jedno w wierszu).
Wyjście: SLOWO<TAB>lemat1,lemat2; słowo nieznane słownikowi (tag ign) daje (nieznane).
"""
import sys

import morfeusz2


def lematy_slowa(morfeusz, slowo):
    lematy = set()
    nieznane = False
    for _, _, interpretacja in morfeusz.analyse(slowo):
        lemat = interpretacja[1].split(":")[0]
        if interpretacja[2] == "ign":
            nieznane = True
        else:
            lematy.add(lemat)
    if lematy:
        return sorted(lematy)
    return ["(nieznane)"] if nieznane else ["(brak)"]


def slowa_z_wejscia(argumenty):
    if argumenty:
        return argumenty
    return [wiersz.strip() for wiersz in sys.stdin if wiersz.strip()]


morfeusz = morfeusz2.Morfeusz()
slowa = slowa_z_wejscia(sys.argv[1:])
if not slowa:
    sys.exit("podaj słowa jako argumenty albo na standardowym wejściu")

for slowo in slowa:
    print(slowo + "\t" + ",".join(lematy_slowa(morfeusz, slowo)))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-tekst-pl` · danaco-id-0442 · plik `scripts/lematy.py`
