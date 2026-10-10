#!/bin/sh
# skill: pgbadger
# danaco-id: danaco-id-0185
# program: pgbadger
# plik: scripts/obciazenie-probne.sh
# Użycie: obciazenie-probne.sh KATALOG PORT
# Włącza w klastrze próbnym (klaster-probny.sh) logowanie potrzebne pgbadger, zakłada bazy sklep
# i crm, wykonuje znane obciążenie (60 zapytań po kluczu, 5 sortowań bez indeksu z plikami
# tymczasowymi, 10 zapytań w bazie crm) i zostawia dziennik w KATALOG/log.txt.
set -e
k="$1"
port="$2"
p() { psql -X -q -h "$k/sock" -p "$port" -U admin -v ON_ERROR_STOP=1 "$@"; }
p -d postgres <<'KONIEC'
ALTER SYSTEM SET log_min_duration_statement = 0;
ALTER SYSTEM SET log_line_prefix = '%m [%p] user=%u,db=%d,app=%a ';
ALTER SYSTEM SET lc_messages = 'C';
ALTER SYSTEM SET log_temp_files = 0;
ALTER SYSTEM SET log_lock_waits = on;
SELECT pg_reload_conf();
KONIEC
p -d postgres -c 'CREATE DATABASE sklep' -c 'CREATE DATABASE crm'
p -d sklep -c 'CREATE TABLE zam AS SELECT g AS id, g % 500 AS klient, (g * 7) % 1000 AS kwota FROM generate_series(1, 50000) g' \
  -c 'ALTER TABLE zam ADD PRIMARY KEY (id)'
for i in $(seq 1 60); do echo "SELECT kwota FROM zam WHERE id = $i;"; done | p -d sklep > /dev/null
for i in 1 2 3 4 5; do echo "SET work_mem = '64kB'; SELECT count(*) FROM (SELECT * FROM zam ORDER BY kwota DESC, id OFFSET $i) s;"; done | p -d sklep > /dev/null
for i in $(seq 1 10); do echo "SELECT $i AS nr;"; done | p -d crm > /dev/null

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pgbadger` · danaco-id-0185 · plik `scripts/obciazenie-probne.sh`
