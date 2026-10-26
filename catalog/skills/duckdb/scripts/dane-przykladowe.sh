#!/usr/bin/env bash
# skill: duckdb
# danaco-id: danaco-id-0130
# program: duckdb
# plik: scripts/dane-przykladowe.sh
# Tworzy w bieżącym katalogu pliki przykładowe: sprzedaz.csv, klienci.json, opiekunowie.csv.
# opiekunowie.csv ma celowo dwóch opiekunów Warszawy, żeby pokazać rozmnożenie wierszy po JOIN.
cat > sprzedaz.csv <<'CSV'
data,produkt,miasto,kwota
2026-01-05,Strona WWW,Warszawa,4500
2026-01-12,Aplikacja mobilna,Krakow,12000
2026-01-20,Strona WWW,Gdansk,3800
2026-02-02,System AI,Warszawa,25000
2026-02-15,Aplikacja mobilna,Wroclaw,9500
2026-02-28,Strona WWW,Warszawa,4100
CSV
cat > klienci.json <<'JSON'
[
  {"id": 1, "nazwa": "Firma Alfa", "miasto": "Warszawa"},
  {"id": 2, "nazwa": "Firma Beta", "miasto": "Krakow"},
  {"id": 3, "nazwa": "Firma Gamma", "miasto": "Gdansk"}
]
JSON
cat > opiekunowie.csv <<'CSV'
miasto,opiekun
Warszawa,Jan Kowalski
Warszawa,Anna Nowak
Krakow,Piotr Zielinski
CSV
echo "utworzono: sprzedaz.csv klienci.json opiekunowie.csv"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `duckdb` · danaco-id-0130 · plik `scripts/dane-przykladowe.sh`
