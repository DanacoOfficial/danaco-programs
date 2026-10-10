#!/bin/bash
# skill: odoo · danaco-id: danaco-id-1094 · program: odoo · plik: scripts/odoo-instancja.sh
# Próbna instancja Odoo w katalogu: prywatny klaster PostgreSQL (tylko TCP 127.0.0.1), rola bez superużytkownika,
# odoo.conf (600) z data_dir; serwer Odoo w tle na wolnym porcie; zatrzymanie obu.
set -eu
akcja="${1:?użycie: odoo-instancja.sh start|serwer|stop <katalog> [baza]}"
katalog="${2:?brak katalogu instancji}"
mkdir -p "$katalog"
cd "$katalog"
wolny_port() { python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'; }
case "$akcja" in
start)
  pg_port=$(wolny_port)
  http_port=$(wolny_port)
  initdb -D pg -U postgres -A trust -E UTF8 --locale=C.UTF-8 > initdb.log 2>&1
  pg_ctl -D pg -l pg.log -o "-p $pg_port -k '' -c listen_addresses=127.0.0.1" -w start > /dev/null
  createuser -h 127.0.0.1 -p "$pg_port" -U postgres --createdb odoo_proba
  umask 077
  cat > odoo.conf <<KONFIG
[options]
addons_path = /danaco-nexus/danaco-programs/aplikacje/odoo/program/addons
data_dir = $PWD/dane
db_host = 127.0.0.1
db_port = $pg_port
db_user = odoo_proba
http_interface = 127.0.0.1
http_port = $http_port
list_db = False
log_level = warn
KONFIG
  echo "$http_port" > odoo.port
  echo "PostgreSQL 127.0.0.1:$pg_port, Odoo ma port $http_port, konfiguracja $PWD/odoo.conf"
  ;;
serwer)
  baza="${3:?brak nazwy bazy}"
  port=$(cat odoo.port)
  odoo -c odoo.conf -d "$baza" --workers=0 > serwer.log 2>&1 < /dev/null &
  echo $! > serwer.pid
  for _ in $(seq 180); do
    if curl -sf "http://127.0.0.1:$port/web/health" > /dev/null; then
      echo "Odoo działa: http://127.0.0.1:$port (PID $(cat serwer.pid))"
      exit 0
    fi
    sleep 1
  done
  echo "Odoo nie odpowiada po 180 s; dziennik:" >&2
  tail -20 serwer.log >&2
  exit 1
  ;;
stop)
  if [ -f serwer.pid ]; then
    kill "$(cat serwer.pid)" 2>/dev/null || true
    rm -f serwer.pid
  fi
  if [ -f pg/postmaster.pid ]; then
    pg_ctl -D pg -m fast -w stop > /dev/null
  fi
  ;;
*)
  echo "nieznana akcja: $akcja" >&2
  exit 2
  ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
