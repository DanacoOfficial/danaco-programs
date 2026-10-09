# skill: faker
# danaco-id: danaco-id-0133
# program: faker
# plik: scripts/generuj-zamowienia.py
"""Zapisuje zamowienia.csv: siedem wierszy z kwotą i datą.

Kolumny: id, klient, nip, produkt, kwota, data.
Uruchamiaj w katalogu, w którym ma powstać plik wynikowy; istniejący plik zostanie nadpisany.
Stałe ziarno daje te same wiersze przy każdym uruchomieniu w tej samej wersji biblioteki.
Interpreter z biblioteką Faker:
/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python3
"""
import csv

from faker import Faker

LICZBA_ZAMOWIEN = 7
ZIARNO = 99

generator = Faker("pl_PL")
Faker.seed(ZIARNO)

with open("zamowienia.csv", "w", newline="", encoding="utf-8") as plik:
    zapis = csv.writer(plik)
    zapis.writerow(["id", "klient", "nip", "produkt", "kwota", "data"])
    for numer in range(1, LICZBA_ZAMOWIEN + 1):
        zapis.writerow(
            [
                numer,
                generator.name(),
                generator.nip(),
                generator.word(),
                generator.pydecimal(left_digits=3, right_digits=2, positive=True),
                generator.date_this_year(),
            ]
        )

print("zapisano zamowienia.csv")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `faker` · danaco-id-0133 · plik `scripts/generuj-zamowienia.py`
