# skill: python-copy · danaco-id: danaco-id-0437 · program: python-copy · plik: scripts/opisy-z-odmiana.py
import sys

from copylib.odmiana import odmien_fraze, z_liczebnikiem

PRODUKTY_DOMYSLNE = [
    ("ekspres do kawy", 3),
    ("młynek ręczny", 5),
    ("dzbanek do mleka", 1),
]


def forma_czasownika(liczba, jeden, dwa_cztery, piec):
    liczba = int(liczba)
    if liczba == 1:
        return jeden
    if liczba % 10 in (2, 3, 4) and liczba % 100 not in (12, 13, 14):
        return dwa_cztery
    return piec


def zbuduj_opis(nazwa, sztuk):
    czasownik = forma_czasownika(sztuk, "Została", "Zostały", "Zostało")
    ilosc = z_liczebnikiem(sztuk, "ostatnia sztuka")
    biernik = odmien_fraze(nazwa, "acc")[0]
    miejscownik = odmien_fraze(nazwa, "loc")[0]
    return (
        f"{czasownik} {ilosc}. Zamów {biernik} z dostawą jutro, "
        f"o {miejscownik} piszą: cichy i solidny."
    )


def wczytaj_produkty(argumenty):
    produkty = []
    for argument in argumenty:
        nazwa, _, sztuk = argument.rpartition(":")
        if not nazwa or not sztuk.isdigit():
            raise SystemExit(f"argument musi mieć postać nazwa:liczba, otrzymano: {argument}")
        produkty.append((nazwa, int(sztuk)))
    return produkty or PRODUKTY_DOMYSLNE


def main():
    for nazwa, sztuk in wczytaj_produkty(sys.argv[1:]):
        print(zbuduj_opis(nazwa, sztuk))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-copy` · danaco-id-0437 · plik `scripts/opisy-z-odmiana.py`
