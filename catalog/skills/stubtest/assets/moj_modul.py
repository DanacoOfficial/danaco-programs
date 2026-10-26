# skill: stubtest
# danaco-id: danaco-id-0893
# program: stubtest
# plik: assets/moj_modul.py
class Kalkulator:
    def __init__(self, start: int = 0) -> None:
        self.wartosc: int = start

    def dodaj(self, x: int) -> "Kalkulator":
        self.wartosc += x
        return self


def pomnoz(a: int, b: int) -> int:
    return a * b


STALA: int = 42

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `stubtest` · danaco-id-0893 · plik `assets/moj_modul.py`
