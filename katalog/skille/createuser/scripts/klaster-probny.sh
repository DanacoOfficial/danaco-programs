#!/bin/sh
# skill: createuser
# danaco-id: danaco-id-0115
# program: createuser
# plik: scripts/klaster-probny.sh
# Użycie: klaster-probny.sh start KATALOG [PORT]
#         klaster-probny.sh stop KATALOG
# Zakłada klaster próbny PostgreSQL z polskim sortowaniem ICU (pl-PL), z gniazdem w KATALOG/sock
# i bez nasłuchu TCP, albo zatrzymuje go trybem fast. Domyślny port to 17120.
# Po starcie ustaw: export PGHOST=KATALOG/sock PGPORT=PORT PGUSER=admin
set -e
akcja="$1"
katalog="$2"
port="${3:-17120}"
case "$akcja" in
  start)
    mkdir -p "$katalog/sock"
    initdb -D "$katalog/dane" --locale-provider=icu --icu-locale=pl-PL --encoding=UTF8 -U admin \
      > "$katalog/initdb.log" 2>&1
    pg_ctl -D "$katalog/dane" -l "$katalog/log.txt" -o "-p $port -k $katalog/sock -h ''" -w start \
      > "$katalog/pg_ctl.log" 2>&1
    ;;
  stop)
    pg_ctl -D "$katalog/dane" stop -m fast
    ;;
  *)
    echo "użycie: klaster-probny.sh start|stop KATALOG [PORT]" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `createuser` · danaco-id-0115 · plik `scripts/klaster-probny.sh`
