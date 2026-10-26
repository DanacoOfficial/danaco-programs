#!/bin/bash
# skill: pg-prove
# danaco-id: danaco-id-1044
# program: pg_prove
# plik: scripts/klaster-testowy.sh
# Tymczasowy klaster PostgreSQL z gniazdem w katalogu roboczym (bez TCP) i baza z pgTAP.
# Użycie: klaster-testowy.sh start <katalog> [baza]  -> wypisuje wiersze export PGHOST/PGPORT/PGUSER/PGDATABASE
#         klaster-testowy.sh stop <katalog>
set -euo pipefail
PGTAP_SQL=/danaco-nexus/danaco-programs/code/pgtap/program/sql/pgtap.sql
tryb=${1:?start albo stop}
kat=$(realpath -m "${2:?katalog klastra}")
baza=${3:-testy}
case "$tryb" in
start)
  mkdir -p "$kat/run"
  initdb -D "$kat/dane" -U testy --auth=trust -E UTF8 --locale-provider=builtin --builtin-locale=C.UTF-8 >"$kat/initdb.log" 2>&1
  port=$(( 20000 + RANDOM % 20000 ))
  while [ -e "$kat/run/.s.PGSQL.$port" ]; do port=$((port + 1)); done
  pg_ctl -D "$kat/dane" -w -l "$kat/serwer.log" \
    -o "-p $port -k $kat/run -c listen_addresses=''" start >/dev/null
  createdb -h "$kat/run" -p "$port" -U testy "$baza"
  psql -q -X -h "$kat/run" -p "$port" -U testy -d "$baza" -v ON_ERROR_STOP=1 -f "$PGTAP_SQL" >/dev/null
  echo "export PGHOST=$kat/run PGPORT=$port PGUSER=testy PGDATABASE=$baza"
  ;;
stop)
  pg_ctl -D "$kat/dane" -m fast -w stop >/dev/null
  ;;
*) echo "nieznany tryb: $tryb" >&2; exit 2 ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pg-prove` · danaco-id-1044 · plik `scripts/klaster-testowy.sh`
