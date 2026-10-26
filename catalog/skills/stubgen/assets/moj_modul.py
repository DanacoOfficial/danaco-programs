# skill: stubgen
# danaco-id: danaco-id-0892
# program: stubgen
# plik: assets/moj_modul.py
class Kalkulator:
    def __init__(self, start: int = 0) -> None:
        self.wartosc = start

    def dodaj(self, x: int) -> "Kalkulator":
        self.wartosc += x
        return self


def pomnoz(a: int, b: int) -> int:
    """Mnoży dwie liczby."""
    return a * b


def bez_typow(a, b=2):
    return a


STALA: int = 42

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `stubgen` · danaco-id-0892 · plik `assets/moj_modul.py`
