#!/usr/bin/env python3
# skill: marimo
# danaco-id: danaco-id-0149
# program: marimo
# plik: scripts/notatnik-probny.py
"""Zapisuje notatnik próbny marimo do prób kontroli, wykonania i eksportu.

Użycie: notatnik-probny.py [PLIK.py] [--blad-definicji | --pandas]
Bez opcji: trzy komórki — import marimo, słownik miasta z kwotami, suma wypisana przez mo.md
(„Suma: 150”). --blad-definicji dopisuje drugą definicję nazwy miasta (marimo check zgłasza
critical[multiple-definitions]); --pandas dodaje komórkę z import pandas, która bez PYTHONPATH
bibliotek python-dane kończy się ModuleNotFoundError.
"""
import sys

NAGLOWEK = 'import marimo\n\n__generated_with = "0.25.0"\napp = marimo.App(width="medium")\n'
KOMORKI = [
    ("", "import marimo as mo", "(mo,)"),
    ("", 'miasta = {"Łódź": 10, "Kraków": 50, "Gdańsk": 90}', "(miasta,)"),
    ("miasta, mo", 'suma = sum(miasta.values())\n    mo.md(f"Suma: {suma}")', "(suma,)"),
]
STOPKA = '\n\nif __name__ == "__main__":\n    app.run()\n'


def komorka(argumenty, kod, zwrot):
    return f"\n\n@app.cell\ndef _({argumenty}):\n    {kod}\n    return {zwrot}\n"


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    plik = argumenty[0] if argumenty else "notatnik.py"
    komorki = list(KOMORKI)
    if "--blad-definicji" in sys.argv:
        komorki.append(("", "miasta = {}", "(miasta,)"))
    if "--pandas" in sys.argv:
        komorki.append(("", "import pandas as pd", "(pd,)"))
    with open(plik, "w", encoding="utf-8") as wyjscie:
        wyjscie.write(NAGLOWEK + "".join(komorka(*k) for k in komorki) + STOPKA)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `marimo` · danaco-id-0149 · plik `scripts/notatnik-probny.py`
