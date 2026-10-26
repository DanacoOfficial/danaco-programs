#!/usr/bin/env python-analiza
# skill: python-analiza
# danaco-id: danaco-id-0197
# program: python-analiza
# plik: scripts/profil-csv.py
"""Użycie: python-analiza profil-csv.py WEJŚCIE.csv WYNIK.html [--minimalny]
Tworzy profil zbioru (data_profiling) w HTML i obok WYNIK.json, a na stdout wypisuje alerty,
liczbę zdublowanych wierszy i odsetek pustych komórek. Pasek postępu wyłączony, żeby nie
zalewać logu; resztki tqdm idą na stderr."""
import json
import sys

import pandas as pd
from data_profiling import ProfileReport

if len(sys.argv) < 3:
    sys.exit("Użycie: profil-csv.py WEJŚCIE.csv WYNIK.html [--minimalny]")
wejscie, wynik = sys.argv[1], sys.argv[2]
minimalny = "--minimalny" in sys.argv[3:]
df = pd.read_csv(wejscie)
profil = ProfileReport(df, title=f"Profil: {wejscie}", minimal=minimalny, progress_bar=False)
profil.to_file(wynik)
dane = json.loads(profil.to_json())
with open(wynik.rsplit(".", 1)[0] + ".json", "w", encoding="utf-8") as plik:
    json.dump(dane, plik, ensure_ascii=False)
tabela = dane["table"]
print(f"wiersze={tabela['n']} kolumny={tabela['n_var']} duplikaty={tabela.get('n_duplicates', 'nie-liczono')} "
      f"puste_komorki={tabela['p_cells_missing']:.1%} tryb={'minimalny' if minimalny else 'pelny'}")
for alert in dane["alerts"]:
    print("alert:", alert)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-analiza` · danaco-id-0197 · plik `scripts/profil-csv.py`
