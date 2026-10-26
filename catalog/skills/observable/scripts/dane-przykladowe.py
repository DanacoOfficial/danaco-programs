# skill: observable
# danaco-id: danaco-id-0156
# program: observable
# plik: scripts/dane-przykladowe.py
"""Deterministyczny zbiór zamówień do prób wzorca raportu: data, godzina, miasto, kategoria, kwota (CSV na wyjściu)."""
import csv
import random
import sys
from datetime import date, timedelta

MIASTA = {"Warszawa": 1.0, "Kraków": 0.62, "Wrocław": 0.55, "Poznań": 0.5, "Gdańsk": 0.46, "Łódź": 0.4,
          "Katowice": 0.34, "Opole": 0.12}
KATEGORIE = {"Dom": (140, 0.35), "Elektronika": (420, 0.25), "Sport": (180, 0.2), "Książki": (55, 0.2)}
RYTM_GODZIN = [0.2, 0.1, 0.05, 0.05, 0.05, 0.1, 0.3, 0.6, 0.9, 1.0, 1.0, 0.95, 1.0, 0.9, 0.85, 0.85, 0.9, 1.0,
               1.2, 1.5, 1.6, 1.3, 0.8, 0.4]
RYTM_TYGODNIA = [1.0, 0.95, 0.9, 0.95, 1.05, 1.2, 1.1]

los = random.Random(2026)
start, koniec = date(2025, 1, 1), date(2026, 9, 30)
wiersze = []
dzien = start
while dzien <= koniec:
    sezon = 1 + 0.25 * (1 if dzien.month in (11, 12) else 0) - 0.1 * (1 if dzien.month in (7, 8) else 0)
    wzrost = 1 + 0.18 * ((dzien - start).days / 365)
    for miasto, waga in MIASTA.items():
        oczekiwane = 9 * waga * sezon * wzrost * RYTM_TYGODNIA[dzien.weekday()]
        for _ in range(int(los.gauss(oczekiwane, oczekiwane ** 0.5))):
            kategoria = los.choices(list(KATEGORIE), [w for _, w in KATEGORIE.values()])[0]
            kwota = max(9.0, los.lognormvariate(0, 0.45) * KATEGORIE[kategoria][0])
            godzina = los.choices(range(24), RYTM_GODZIN)[0]
            wiersze.append((dzien.isoformat(), godzina, miasto, kategoria, f"{kwota:.2f}"))
    dzien += timedelta(days=1)

sys.stdout.reconfigure(encoding="utf-8")
wyjscie = csv.writer(sys.stdout, lineterminator="\n")
wyjscie.writerow(["data", "godzina", "miasto", "kategoria", "kwota"])
wyjscie.writerows(wiersze)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `observable` · danaco-id-0156 · plik `scripts/dane-przykladowe.py`
