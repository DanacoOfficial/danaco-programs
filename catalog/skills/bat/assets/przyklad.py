"""skill: bat | danaco-id: danaco-id-0637 | program: bat | plik: assets/przyklad.py"""


def suma(wartosci):
    wynik = 0
    for wartosc in wartosci:
        wynik = wynik + wartosc
    return wynik


def srednia(wartosci):
    if not wartosci:
        return 0
    return suma(wartosci) / len(wartosci)


if __name__ == "__main__":
    print(srednia([1, 2, 3]))

"""© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. Skill `bat` · danaco-id-0637 · plik `assets/przyklad.py`"""
