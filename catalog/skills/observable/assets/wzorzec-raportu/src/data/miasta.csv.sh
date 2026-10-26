#!/usr/bin/env bash
# skill: observable
# danaco-id: danaco-id-0156
# program: observable
# plik: assets/wzorzec-raportu/src/data/miasta.csv.sh
# Przychód, liczba zamówień i średnia wartość koszyka według miast, bez rekordów jednostkowych.
set -euo pipefail
katalog="$(cd "$(dirname "$0")" && pwd)"
duckdb -csv -c "
  SELECT miasto, round(sum(kwota), 2) AS przychod, count(*) AS zamowien, round(avg(kwota), 2) AS koszyk
  FROM read_csv('$katalog/zamowienia.csv', header = true)
  GROUP BY miasto ORDER BY przychod DESC"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `observable` · danaco-id-0156 · plik `assets/wzorzec-raportu/src/data/miasta.csv.sh`
