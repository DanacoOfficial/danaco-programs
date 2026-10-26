#!/bin/sh
# skill: pg-createsubscriber
# danaco-id: danaco-id-0169
# program: pg_createsubscriber
# plik: scripts/klaster-probny.sh
# Klaster próbny PostgreSQL 18: dane w KATALOG/dane, gniazdo w samym KATALOG (krótka ścieżka),
# bez TCP, ICU pl-PL, superużytkownik admin z trust. Użycie: start KATALOG PORT | stop KATALOG.
set -e
akcja="$1"
katalog="$2"
port="$3"
case "$akcja" in
  start)
    if [ "${#katalog}" -gt 92 ]; then
      echo "klaster-probny.sh: ścieżka $katalog jest za długa na gniazdo (limit 107 bajtów)" >&2
      exit 65
    fi
    shift 3
    initdb -D "$katalog/dane" -U admin --auth=trust --locale-provider=icu --icu-locale=pl-PL -E UTF8 "$@" \
      > "$katalog/initdb.log" 2>&1
    pg_ctl -D "$katalog/dane" -l "$katalog/serwer.log" -o "-p $port -k $katalog -h ''" -w start > /dev/null
    ;;
  stop)
    pg_ctl -D "$katalog/dane" -m fast -w stop > /dev/null
    ;;
  *)
    echo "użycie: klaster-probny.sh start KATALOG PORT [OPCJE_INITDB...] | stop KATALOG" >&2
    exit 64
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pg-createsubscriber` · danaco-id-0169 · plik `scripts/klaster-probny.sh`
