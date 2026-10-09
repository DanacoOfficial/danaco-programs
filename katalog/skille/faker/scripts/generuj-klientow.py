# skill: faker
# danaco-id: danaco-id-0133
# program: faker
# plik: scripts/generuj-klientow.py
"""Zapisuje klienci.json: pięć spójnych rekordów firm.

Pola rekordu: nazwa firmy, NIP, REGON, adres, e-mail, telefon, osoba kontaktowa.
Uruchamiaj w katalogu, w którym ma powstać plik wynikowy; istniejący plik zostanie nadpisany.
Stałe ziarno daje te same rekordy przy każdym uruchomieniu w tej samej wersji biblioteki.
Interpreter z biblioteką Faker:
/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python3
"""
import json

from faker import Faker

LICZBA_KLIENTOW = 5
ZIARNO = 123

generator = Faker("pl_PL")
Faker.seed(ZIARNO)

klienci = [
    {
        "nazwa_firmy": generator.company(),
        "nip": generator.nip(),
        "regon": generator.regon(),
        "adres": generator.address(),
        "email": generator.company_email(),
        "telefon": generator.phone_number(),
        "osoba_kontaktowa": generator.name(),
    }
    for _ in range(LICZBA_KLIENTOW)
]

with open("klienci.json", "w", encoding="utf-8") as plik:
    json.dump(klienci, plik, ensure_ascii=False, indent=2)

print("zapisano", len(klienci), "klientow")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `faker` · danaco-id-0133 · plik `scripts/generuj-klientow.py`
