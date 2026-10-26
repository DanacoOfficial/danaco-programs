# skill: global
# danaco-id: danaco-id-0717
# program: global
# plik: assets/przelicznik.py
"""Prosty przelicznik walut - material testowy do indeksowania kodu (gtags/opengrok)."""


def przelicz_na_pln(kwota, kurs):
    """Przelicza kwote w walucie obcej na PLN wedlug podanego kursu."""
    return kwota * kurs


class Kalkulator:
    """Trzyma biezacy kurs i udostepnia przeliczenie."""

    def __init__(self, kurs):
        self.kurs = kurs

    def przelicz(self, kwota):
        return przelicz_na_pln(kwota, self.kurs)


if __name__ == "__main__":
    kalkulator = Kalkulator(4.30)
    print(kalkulator.przelicz(100))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `global` · danaco-id-0717 · plik `assets/przelicznik.py`
