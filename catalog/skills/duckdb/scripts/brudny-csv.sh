#!/usr/bin/env bash
# skill: duckdb
# danaco-id: danaco-id-0130
# program: duckdb
# plik: scripts/brudny-csv.sh
# Tworzy plik CSV z kolumnami id i kwota oraz jednym wierszem z tekstem w kolumnie liczbowej na końcu.
# Użycie: brudny-csv.sh LICZBA_POPRAWNYCH_WIERSZY [PLIK]; domyślnie plik brudne.csv
liczba="${1:?podaj liczbę poprawnych wierszy}"
plik="${2:-brudne.csv}"
duckdb -c "COPY (SELECT i AS id, round(i * 1.5, 2) AS kwota FROM range(1, ${liczba} + 1) t(i)) TO '${plik}' (HEADER)"
printf '%s,brak danych\n' "$((liczba + 1))" >> "$plik"
echo "utworzono: ${plik} (${liczba} poprawnych wierszy i 1 błędny)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `duckdb` · danaco-id-0130 · plik `scripts/brudny-csv.sh`
