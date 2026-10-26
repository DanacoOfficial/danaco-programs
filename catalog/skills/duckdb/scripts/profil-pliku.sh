#!/usr/bin/env bash
# skill: duckdb
# danaco-id: danaco-id-0130
# program: duckdb
# plik: scripts/profil-pliku.sh
# Profil pliku przed analizą: liczba wierszy, typy wykryte przez DuckDB, statystyki kolumn.
# Użycie: profil-pliku.sh PLIK [OPCJE_READ_CSV]
#   profil-pliku.sh eksport.csv "delim=';', decimal_separator=',', dateformat='%d.%m.%Y', encoding='CP1250'"
# Parquet i JSON: bez opcji. Wynik trafia na standardowe wyjście w trybie markdown.
set -euo pipefail
plik="${1:?podaj plik}"
opcje="${2:-}"
case "$plik" in
  *.parquet) zrodlo="read_parquet('$plik')" ;;
  *.json|*.ndjson|*.jsonl) zrodlo="read_json_auto('$plik')" ;;
  *) zrodlo="read_csv('$plik'${opcje:+, $opcje})" ;;
esac
duckdb -markdown -c "
SELECT count(*) AS wiersze FROM $zrodlo;
DESCRIBE SELECT * FROM $zrodlo;
SELECT column_name, column_type, null_percentage, approx_unique, min, max FROM (SUMMARIZE SELECT * FROM $zrodlo);"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `duckdb` · danaco-id-0130 · plik `scripts/profil-pliku.sh`
