#!/usr/bin/env bash
# skill: odoo
# danaco-id: danaco-id-1094
# program: odoo
# plik: scripts/klaster-pg.sh
# Klaster PostgreSQL do prób Odoo: nasłuch tylko na 127.0.0.1 (bez gniazda Unix, bo ścieżka gniazda w głębokim katalogu przekracza 107 bajtów), rola odoo_projekt bez uprawnień superużytkownika.
# Użycie: klaster-pg.sh start KATALOG PORT   zakłada klaster w KATALOG/pg i uruchamia go
#         klaster-pg.sh stop KATALOG         zatrzymuje klaster
# Uwierzytelnianie trust jest dopuszczalne wyłącznie w klastrze próbnym; w projekcie rola dostaje hasło.
set -euo pipefail
polecenie=${1:?użycie: klaster-pg.sh start KATALOG PORT | stop KATALOG}
katalog=$(realpath -m "${2:?podaj katalog}")
case "$polecenie" in
start)
  port=${3:?podaj port powyżej 20000}
  mkdir -p "$katalog"
  initdb -D "$katalog/pg" -U postgres --auth=trust -E UTF8 --locale=C.UTF-8 > "$katalog/initdb.log" 2>&1
  pg_ctl -D "$katalog/pg" -l "$katalog/pg.log" -o "-p $port -c listen_addresses=127.0.0.1 -c unix_socket_directories=''" -w start > /dev/null
  createuser -h 127.0.0.1 -p "$port" -U postgres --createdb odoo_projekt
  echo "klaster PostgreSQL działa: 127.0.0.1:$port, rola odoo_projekt"
  ;;
stop)
  pg_ctl -D "$katalog/pg" -m fast -w stop > /dev/null
  echo "klaster zatrzymany"
  ;;
*)
  echo "użycie: klaster-pg.sh start KATALOG PORT | stop KATALOG" >&2
  exit 2
  ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `odoo` · danaco-id-1094 · plik `scripts/klaster-pg.sh`
