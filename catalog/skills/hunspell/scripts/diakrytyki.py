#!/usr/bin/env python3
# skill: hunspell
# danaco-id: danaco-id-0405
# program: hunspell
# plik: scripts/diakrytyki.py
"""Z wyjścia `hunspell -a` wybiera poprawki różniące się wyłącznie polskimi znakami diakrytycznymi.

Użycie: hunspell -d pl_PL -l tekst.txt | sort -u | hunspell -a -d pl_PL | diakrytyki.py
Wypisuje pary „błędne<TAB>poprawne”. Sugestia jest przyjmowana tylko wtedy, gdy po usunięciu
znaków diakrytycznych jest identyczna z błędnym słowem (np. bledami → błędami); słowa pisane
łącznie, błędne formy i literówki zostają do decyzji człowieka, bo pierwsza sugestia bywa zła.
"""
import sys
import unicodedata


def bez_znakow(slowo):
    slowo = slowo.replace("ł", "l").replace("Ł", "L")
    rozlozone = unicodedata.normalize("NFD", slowo)
    return "".join(znak for znak in rozlozone if unicodedata.category(znak) != "Mn")


def main():
    for wiersz in sys.stdin:
        if not wiersz.startswith("&"):
            continue
        naglowek, sugestie = wiersz.rstrip("\n").split(": ", 1)
        slowo = naglowek.split()[1]
        for sugestia in sugestie.split(", "):
            if sugestia != slowo and bez_znakow(sugestia) == slowo:
                print(f"{slowo}\t{sugestia}")
                break


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hunspell` · danaco-id-0405 · plik `scripts/diakrytyki.py`
