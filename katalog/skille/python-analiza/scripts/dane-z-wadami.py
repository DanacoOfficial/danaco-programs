#!/usr/bin/env python-analiza
# skill: python-analiza
# danaco-id: danaco-id-0197
# program: python-analiza
# plik: scripts/dane-z-wadami.py
"""Użycie: python-analiza dane-z-wadami.py WYNIK.csv [WIERSZE]
Tworzy zbiór sklepu z celowymi wadami do ćwiczenia czytania profilu: stała kolumna kraj,
300 zdublowanych wierszy, cena_brutto wyliczana z ceny, 15% braków wieku, 90% zerowych rabatów,
zerowe ilości i rzadka klasa zwrot (3%). Ziarno stałe, więc wynik jest powtarzalny."""
import sys

import numpy as np
import pandas as pd

if len(sys.argv) < 2:
    sys.exit("Użycie: dane-z-wadami.py WYNIK.csv [WIERSZE]")
n = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
r = np.random.default_rng(7)
cena = r.uniform(5, 500, n).round(2)
df = pd.DataFrame({
    "id": np.arange(1, n + 1),
    "miasto": r.choice(["Warszawa", "Kraków", "Łódź", "Gdańsk", "Poznań"], n),
    "kraj": "PL",
    "cena": cena,
    "cena_brutto": (cena * 1.23).round(2),
    "ilosc": r.poisson(1.5, n),
    "rabat": np.where(r.random(n) < 0.9, 0.0, r.uniform(0.05, 0.3, n).round(2)),
    "wiek": np.where(r.random(n) < 0.15, np.nan, r.integers(18, 80, n)),
    "zwrot": (r.random(n) < 0.03).astype(int),
})
df = pd.concat([df, df.sample(300, random_state=1)], ignore_index=True)
df.to_csv(sys.argv[1], index=False)
print(f"zapisano {sys.argv[1]}: {len(df)} wierszy, {len(df.columns)} kolumn")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-analiza` · danaco-id-0197 · plik `scripts/dane-z-wadami.py`
