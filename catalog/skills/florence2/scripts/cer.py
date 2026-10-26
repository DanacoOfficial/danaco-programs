#!/usr/bin/env python3
# skill: florence2
# danaco-id: danaco-id-0034
# program: florence2
# plik: scripts/cer.py
import sys

UZYCIE = "Użycie: python3 cer.py WZORZEC.txt WYNIK.txt (odsetek błędów znaków i polskie znaki)"
POLSKIE_ZNAKI = set('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ')


def normalizuj(tekst):
    return ' '.join(tekst.split())


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return normalizuj(plik.read())


def odleglosc_edycyjna(wzorzec, wynik):
    wiersz = list(range(len(wynik) + 1))
    for i in range(1, len(wzorzec) + 1):
        poprzednia, wiersz[0] = wiersz[0], i
        for j in range(1, len(wynik) + 1):
            koszt = poprzednia + (wzorzec[i - 1] != wynik[j - 1])
            poprzednia, wiersz[j] = wiersz[j], min(wiersz[j] + 1, wiersz[j - 1] + 1, koszt)
    return wiersz[-1]


def main():
    if len(sys.argv) != 3:
        sys.exit(UZYCIE)
    wzorzec, wynik = wczytaj(sys.argv[1]), wczytaj(sys.argv[2])
    if not wzorzec:
        sys.exit("Wzorzec jest pusty")
    cer = 100 * odleglosc_edycyjna(wzorzec, wynik) / len(wzorzec)
    we_wzorcu = sum(1 for znak in wzorzec if znak in POLSKIE_ZNAKI)
    w_wyniku = sum(1 for znak in wynik if znak in POLSKIE_ZNAKI)
    print(f'CER {cer:.1f}%  polskie znaki we wzorcu {we_wzorcu}, w wyniku {w_wyniku}')


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `florence2` · danaco-id-0034 · plik `scripts/cer.py`
