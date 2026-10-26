# skill: python-api-pl
# danaco-id: danaco-id-0105
# program: python-api-pl
# plik: scripts/walidacja-identyfikatorow.py
import argparse
import sys

WAGI_NIP = (6, 5, 7, 2, 3, 4, 5, 6, 7)
KOD_KRAJU_PL = "2521"


def oczysc(wartosc):
    return "".join(znak for znak in wartosc if znak.isdigit())


def nip_poprawny(wartosc):
    cyfry = oczysc(wartosc)
    if len(cyfry) != 10:
        return False
    suma = sum(int(cyfra) * waga for cyfra, waga in zip(cyfry[:9], WAGI_NIP))
    return suma % 11 == int(cyfry[9])


def nrb_poprawny(wartosc):
    cyfry = oczysc(wartosc)
    if len(cyfry) != 26:
        return False
    przestawiony = cyfry[2:] + KOD_KRAJU_PL + cyfry[:2]
    return int(przestawiony) % 97 == 1


def main():
    parser = argparse.ArgumentParser(description="Sprawdza sumy kontrolne numerów NIP i NRB")
    parser.add_argument("rodzaj", choices=("nip", "nrb"))
    parser.add_argument("wartosc", help="numer; spacje i myślniki są pomijane")
    argumenty = parser.parse_args()
    sprawdzenie = nip_poprawny if argumenty.rodzaj == "nip" else nrb_poprawny
    poprawny = sprawdzenie(argumenty.wartosc)
    print(f"{argumenty.rodzaj.upper()} {oczysc(argumenty.wartosc)}: {'poprawny' if poprawny else 'niepoprawny'}")
    if not poprawny:
        sys.exit(1)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-api-pl` · danaco-id-0105 · plik `scripts/walidacja-identyfikatorow.py`
