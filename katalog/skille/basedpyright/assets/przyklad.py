# skill: basedpyright
# danaco-id: danaco-id-0634
# program: basedpyright
# plik: assets/przyklad.py
import json
from typing import Any, Optional


def zly_typ(x: int) -> str:
    return x


def dlugosc(tekst: Optional[str]) -> int:
    return len(tekst)


def bez_adnotacji(a, b):
    return a + b


def wczytaj(sciezka: str) -> dict[str, int]:
    with open(sciezka) as f:
        dane = json.load(f)
    return dane


def dowolny(obiekt: Any) -> None:
    obiekt.metoda()


def licz(elementy: list[int]) -> int:
    sorted(elementy)
    return sum(elementy)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `basedpyright` · danaco-id-0634 · plik `assets/przyklad.py`
