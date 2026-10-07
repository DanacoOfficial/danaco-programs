#!/usr/bin/env python3
# skill: dziel-wyrazy
# danaco-id: danaco-id-0396
# program: dziel-wyrazy
# plik: scripts/popraw-dzielenie.py
# Usuwa miękkie dywizy z adresów WWW, e-maili i nazw. Użycie: popraw-dzielenie.py PLIK [NAZWA...]

import re
import sys

MIEKKI_DYWIZ = chr(0xAD)
SPACJA_ZEROWEJ_SZEROKOSCI = chr(0x200B)
NAZWY_DOMYSLNE = ["Danaco", "Nexus"]
WZORZEC_ADRESU = r"(https?://|www\.)[^\s<\"]+"
WZORZEC_EMAILA = rf"[\w.{MIEKKI_DYWIZ}+-]+@[\w{MIEKKI_DYWIZ}.-]+"
KOMUNIKAT_UZYCIA = "Użycie: popraw-dzielenie.py PLIK [NAZWA...]"


def oczysc(dopasowanie):
    tekst = dopasowanie.group(0)
    return tekst.replace(MIEKKI_DYWIZ, "").replace(SPACJA_ZEROWEJ_SZEROKOSCI, "")


def oczysc_adresy(tekst):
    return re.sub(WZORZEC_ADRESU, oczysc, tekst)


def oczysc_emaile(tekst):
    return re.sub(WZORZEC_EMAILA, oczysc, tekst)


def odtworz_nazwy(tekst, nazwy):
    for nazwa in nazwy:
        wzorzec = (MIEKKI_DYWIZ + "?").join(re.escape(litera) for litera in nazwa)
        tekst = re.sub(wzorzec, nazwa, tekst)
    return tekst


def przetworz(tekst, nazwy):
    tekst = oczysc_adresy(tekst)
    tekst = oczysc_emaile(tekst)
    return odtworz_nazwy(tekst, nazwy)


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return plik.read()


def wybierz_nazwy(argumenty):
    if argumenty:
        return argumenty
    return NAZWY_DOMYSLNE


def policz_dywizy(tekst):
    return tekst.count(MIEKKI_DYWIZ)


def zglos_usuniete(przed, po):
    usuniete = policz_dywizy(przed) - policz_dywizy(po)
    sys.stderr.write(f"Usunięto miękkich dywizów: {usuniete}\n")


def main():
    if len(sys.argv) < 2:
        sys.exit(KOMUNIKAT_UZYCIA)
    nazwy = wybierz_nazwy(sys.argv[2:])
    tekst = wczytaj(sys.argv[1])
    wynik = przetworz(tekst, nazwy)
    zglos_usuniete(tekst, wynik)
    sys.stdout.write(wynik)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dziel-wyrazy` · danaco-id-0396 · plik `scripts/popraw-dzielenie.py`
