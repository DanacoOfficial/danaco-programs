#!/bin/sh
# skill: psql
# danaco-id: danaco-id-0194
# program: psql
# plik: scripts/klaster-probny.sh
# Użycie: klaster-probny.sh start KATALOG PORT [--rozszerzenia] | stop KATALOG
# Klaster próbny: ICU pl-PL, superużytkownik admin, gniazdo KATALOG/sock, bez TCP.
# --rozszerzenia dopisuje ścieżki pgvector i PostGIS (extension_control_path, dynamic_library_path).
set -e
akcja="$1"
katalog="$2"
port="${3:-17300}"
serwery=/danaco-nexus/danaco-programs/servers
case "$akcja" in
  start)
    mkdir -p "$katalog/sock"
    initdb -D "$katalog/dane" --locale-provider=icu --icu-locale=pl-PL -E UTF8 -U admin --auth=trust \
      > "$katalog/initdb.log" 2>&1
    if [ "$4" = "--rozszerzenia" ]; then
      cat >> "$katalog/dane/postgresql.conf" <<KONF
extension_control_path = '\$system:$serwery/pgvector/program/usr/share/postgresql/18:$serwery/postgis/program/usr/share/postgresql/18'
dynamic_library_path = '\$libdir:$serwery/pgvector/program/usr/lib/postgresql/18/lib:$serwery/postgis/program/usr/lib/postgresql/18/lib'
KONF
    fi
    pg_ctl -D "$katalog/dane" -l "$katalog/log.txt" -o "-p $port -k $katalog/sock -h ''" -w start \
      > "$katalog/pg_ctl.log" 2>&1
    ;;
  stop)
    pg_ctl -D "$katalog/dane" stop -m fast > /dev/null
    ;;
  *)
    echo "użycie: klaster-probny.sh start KATALOG PORT [--rozszerzenia] | stop KATALOG" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `psql` · danaco-id-0194 · plik `scripts/klaster-probny.sh`
