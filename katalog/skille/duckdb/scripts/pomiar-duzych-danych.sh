#!/usr/bin/env bash
# skill: duckdb
# danaco-id: danaco-id-0130
# program: duckdb
# plik: scripts/pomiar-duzych-danych.sh
# Pomiar czasu i szczytu pamięci na danych zbliżonych do prawdziwych: generuje CSV z LICZBA wierszy,
# zamienia na Parquet i mierzy to samo zapytanie na obu formatach.
# Użycie: pomiar-duzych-danych.sh [LICZBA_WIERSZY=2000000] [WATKI=4]
#   60 mln wierszy to 5,5 GB CSV i ok. 3 minuty pracy; przy więcej niż 4 wątkach na serwerze
#   współdzielonym uruchamiaj przez narzędzie ciężkich prób.
# Szczyt pamięci mierzy /usr/bin/time (RSS procesu duckdb), czas to czas zegarowy.
set -euo pipefail
n="${1:-2000000}"
watki="${2:-4}"
limit="6GB"
mierz() { nice -n 10 /usr/bin/time -f "%e s, szczyt pamieci %M KB" "$@" 2>&1 >/dev/null | tail -1; }
ustaw="SET threads=$watki; SET memory_limit='$limit';"

nice -n 10 duckdb -c "$ustaw COPY (SELECT i AS id, DATE '2024-01-01' + (i % 900)::INT AS data,
  ['Strona WWW','System AI','Hosting','Audyt'][1 + i % 4] AS produkt,
  ['Warszawa','Krakow','Wroclaw','Gdansk','Poznan','Lodz'][1 + (i*7) % 6] AS miasto,
  round(50 + (hash(i) % 500000)/100.0, 2) AS kwota,
  'zamowienie-' || (hash(i) % 1000000) || '-' || repeat('x', 20 + i % 30) AS opis
  FROM range($n) t(i)) TO 'pomiar.csv' (HEADER)"
echo "wiersze: $n, CSV: $(du -h pomiar.csv | cut -f1)"
zapytanie="SELECT miasto, count(*), sum(kwota)::BIGINT FROM '%s' GROUP BY ALL"
printf 'CSV, grupowanie:      '; mierz duckdb -c "$ustaw $(printf "$zapytanie" pomiar.csv)"
printf 'CSV do Parquet:       '; mierz duckdb -c "$ustaw COPY (FROM 'pomiar.csv') TO 'pomiar.parquet' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 1000000)"
echo "Parquet: $(du -h pomiar.parquet | cut -f1)"
printf 'Parquet, grupowanie:  '; mierz duckdb -c "$ustaw $(printf "$zapytanie" pomiar.parquet)"
printf 'Parquet, filtr:       '; mierz duckdb -c "$ustaw SELECT count(*) FROM 'pomiar.parquet' WHERE data = '2025-03-01' AND miasto = 'Lodz'"
printf 'Parquet, okno:        '; mierz duckdb -c "$ustaw SELECT count(*) FROM (SELECT sum(kwota) OVER (PARTITION BY produkt ORDER BY id) FROM 'pomiar.parquet')"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `duckdb` · danaco-id-0130 · plik `scripts/pomiar-duzych-danych.sh`
