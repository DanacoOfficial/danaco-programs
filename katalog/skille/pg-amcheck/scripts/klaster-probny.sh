#!/bin/sh
# skill: pg-amcheck
# danaco-id: danaco-id-0162
# program: pg_amcheck
# plik: scripts/klaster-probny.sh
# Użycie: klaster-probny.sh start KATALOG PORT ["OPCJE_SERWERA"] | stop KATALOG
# Klaster próbny: ICU pl-PL, superużytkownik admin, gniazdo KATALOG/sock, bez TCP; OPCJE_SERWERA trafiają do postgres.
set -e
akcja="$1"
katalog="$2"
port="${3:-17315}"
case "$akcja" in
  start)
    mkdir -p "$katalog/sock"
    initdb -D "$katalog/dane" --locale-provider=icu --icu-locale=pl-PL -E UTF8 -U admin --auth=trust \
      > "$katalog/initdb.log" 2>&1
    pg_ctl -D "$katalog/dane" -l "$katalog/log.txt" -o "-p $port -k $katalog/sock -h '' $4" -w start \
      > "$katalog/pg_ctl.log" 2>&1
    ;;
  stop)
    pg_ctl -D "$katalog/dane" stop -m fast > /dev/null
    ;;
  *)
    echo "użycie: klaster-probny.sh start KATALOG PORT [OPCJE_SERWERA] | stop KATALOG" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pg-amcheck` · danaco-id-0162 · plik `scripts/klaster-probny.sh`
