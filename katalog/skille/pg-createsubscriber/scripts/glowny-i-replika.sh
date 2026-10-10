#!/bin/sh
# skill: pg-createsubscriber
# danaco-id: danaco-id-0169
# program: pg_createsubscriber
# plik: scripts/glowny-i-replika.sh
# Serwer główny próbny KATALOG/a (działa, baza sklep z tabelą t i wierszem 1) oraz jego zatrzymana replika
# fizyczna KATALOG/b/dane z pg_basebackup -R. OPCJE_INITDB trafiają do serwera głównego (np. -c wal_level=logical).
# Użycie: start KATALOG PORT_A [OPCJE_INITDB...] | stop KATALOG
set -e
akcja="$1"
k="$2"
case "$akcja" in
  start)
    pa="$3"
    shift 3
    mkdir -p "$k/a" "$k/b"
    sh "$(dirname "$0")/klaster-probny.sh" start "$k/a" "$pa" "$@"
    psql -X -q -h "$k/a" -p "$pa" -U admin -d postgres -c "CREATE DATABASE sklep"
    psql -X -q -h "$k/a" -p "$pa" -U admin -d sklep -c "CREATE TABLE t (id int PRIMARY KEY)" -c "INSERT INTO t VALUES (1)"
    pg_basebackup -h "$k/a" -p "$pa" -U admin -D "$k/b/dane" -c fast -R
    ;;
  stop)
    for s in a b; do
      pg_ctl -D "$k/$s/dane" status > /dev/null 2>&1 && pg_ctl -D "$k/$s/dane" -m fast -w stop > /dev/null
    done
    exit 0
    ;;
  *)
    echo "użycie: glowny-i-replika.sh start KATALOG PORT_A [OPCJE_INITDB...] | stop KATALOG" >&2
    exit 64
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pg-createsubscriber` · danaco-id-0169 · plik `scripts/glowny-i-replika.sh`
