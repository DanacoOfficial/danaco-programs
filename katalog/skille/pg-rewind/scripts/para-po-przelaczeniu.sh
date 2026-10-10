#!/bin/sh
# skill: pg-rewind
# danaco-id: danaco-id-0178
# program: pg_rewind
# plik: scripts/para-po-przelaczeniu.sh
# Para klastrów próbnych po przełączeniu awaryjnym: KATALOG/a (dawny główny, zatrzymany czysto, z wierszem 99,
# którego nowy główny nie ma) i KATALOG/b (replika z pg_basebackup -R, promowana, z wierszem 2). Tabela t.
# Użycie: start KATALOG PORT_A PORT_B | stop KATALOG
set -e
akcja="$1"
k="$2"
case "$akcja" in
  start)
    pa="$3"
    pb="$4"
    mkdir -p "$k/a" "$k/b"
    sh "$(dirname "$0")/klaster-probny.sh" start "$k/a" "$pa" -c wal_keep_size=128MB
    psql -X -q -h "$k/a" -p "$pa" -U admin -d postgres -c "CREATE TABLE t (id int)" -c "INSERT INTO t VALUES (1)"
    pg_basebackup -h "$k/a" -p "$pa" -U admin -D "$k/b/dane" -c fast -R
    pg_ctl -D "$k/b/dane" -l "$k/b/serwer.log" -o "-p $pb -k $k/b -h ''" -w start > /dev/null
    pg_ctl -D "$k/b/dane" -w promote > /dev/null
    psql -X -q -h "$k/b" -p "$pb" -U admin -d postgres -c "INSERT INTO t VALUES (2)"
    psql -X -q -h "$k/a" -p "$pa" -U admin -d postgres -c "INSERT INTO t VALUES (99)"
    pg_ctl -D "$k/a/dane" -m fast -w stop > /dev/null
    ;;
  stop)
    for s in a b; do
      pg_ctl -D "$k/$s/dane" status > /dev/null 2>&1 && pg_ctl -D "$k/$s/dane" -m fast -w stop > /dev/null
    done
    exit 0
    ;;
  *)
    echo "użycie: para-po-przelaczeniu.sh start KATALOG PORT_A PORT_B | stop KATALOG" >&2
    exit 64
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pg-rewind` · danaco-id-0178 · plik `scripts/para-po-przelaczeniu.sh`
