# skill: odmiana
# danaco-id: danaco-id-0424
# program: odmiana
# plik: scripts/forma-liczebnika.py
"""Wybiera formę zgodną z liczebnikiem: jeden, dwa do cztery (poza 12-14) albo pięć i więcej.

Użycie: python3 forma-liczebnika.py LICZBA FORMA_1 FORMA_2_4 FORMA_5 [--ulamek FORMA]
Przykład: python3 forma-liczebnika.py 3 Została Zostały Zostało wypisuje Zostały. Liczby ułamkowe (2,5) wymagają --ulamek,
bo po nich rzeczownik stoi w dopełniaczu liczby pojedynczej.
"""
import argparse
import sys


def klasa_liczebnika(liczba):
    reszta10 = liczba % 10
    reszta100 = liczba % 100
    if liczba == 1:
        return "jeden"
    if 2 <= reszta10 <= 4 and not 12 <= reszta100 <= 14:
        return "dwa-cztery"
    return "piec"


parser = argparse.ArgumentParser(description="Forma zgodna z liczebnikiem")
parser.add_argument("liczba")
parser.add_argument("forma_1")
parser.add_argument("forma_2_4")
parser.add_argument("forma_5")
parser.add_argument("--ulamek", help="forma dla liczb ułamkowych")
opcje = parser.parse_args()

tekst = opcje.liczba.replace(",", ".")
try:
    wartosc = float(tekst)
except ValueError:
    sys.exit(f"liczba nie jest liczbą: {opcje.liczba}")

if wartosc != int(wartosc):
    if opcje.ulamek is None:
        sys.exit("liczba ułamkowa wymaga opcji --ulamek")
    print(opcje.ulamek)
    sys.exit(0)

wybor = {"jeden": opcje.forma_1, "dwa-cztery": opcje.forma_2_4, "piec": opcje.forma_5}
print(wybor[klasa_liczebnika(abs(int(wartosc)))])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `odmiana` · danaco-id-0424 · plik `scripts/forma-liczebnika.py`
