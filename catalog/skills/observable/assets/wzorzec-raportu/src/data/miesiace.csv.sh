#!/usr/bin/env bash
# skill: observable
# danaco-id: danaco-id-0156
# program: observable
# plik: assets/wzorzec-raportu/src/data/miesiace.csv.sh
# Przychód i liczba zamówień według miesięcy; DuckDB agreguje 25 tys. wierszy do 21, do przeglądarki trafia wynik.
set -euo pipefail
katalog="$(cd "$(dirname "$0")" && pwd)"
duckdb -csv -c "
  SELECT strftime(date_trunc('month', data), '%Y-%m-%d') AS miesiac,
         year(data) AS rok, month(data) AS nr_miesiaca,
         round(sum(kwota), 2) AS przychod, count(*) AS zamowien
  FROM read_csv('$katalog/zamowienia.csv', header = true, types = {'data': 'DATE'})
  GROUP BY 1, 2, 3 ORDER BY 1"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `observable` · danaco-id-0156 · plik `assets/wzorzec-raportu/src/data/miesiace.csv.sh`
