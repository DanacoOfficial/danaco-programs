# skill: typer
# danaco-id: danaco-id-0902
# program: typer
# plik: assets/raport.py
"""Wzorcowa funkcja uruchamiana poleceniem typer.

Parametr bez wartości domyślnej (okres) staje się argumentem pozycyjnym,
parametr z wartością domyślną (n) staje się opcją --n.
Użycie: typer raport.py run 2026-09 --n 3
Wynik: wiersz "2026-09 3".
"""


def main(okres: str, n: int = 1):
    print(okres, n)


# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `typer` · danaco-id-0902 · plik `assets/raport.py`
