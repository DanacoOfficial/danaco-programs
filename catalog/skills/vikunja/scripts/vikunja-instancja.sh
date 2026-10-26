#!/bin/bash
# skill: vikunja · danaco-id: danaco-id-1113 · program: vikunja · plik: scripts/vikunja-instancja.sh
# Instancja Vikunji w katalogu projektu: przygotuj (config.yml, SQLite, migracje), start i stop serwera w tle.
set -eu
akcja="${1:?użycie: vikunja-instancja.sh przygotuj|start|stop <katalog> [port]}"
katalog="${2:?brak katalogu instancji}"
mkdir -p "$katalog"
cd "$katalog"
case "$akcja" in
przygotuj)
  port="${3:-$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')}"
  umask 077
  mkdir -p pliki
  sekret=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
  cat > config.yml <<KONFIG
service:
  interface: "127.0.0.1:$port"
  publicurl: "http://127.0.0.1:$port/"
  secret: "$sekret"
  enableregistration: false
  timezone: "Europe/Warsaw"
database:
  type: "sqlite"
  path: "$PWD/vikunja.db"
files:
  basepath: "$PWD/pliki"
log:
  level: "WARNING"
KONFIG
  echo "$port" > vikunja.port
  vikunja migrate --config config.yml > migracja.log 2>&1
  echo "instancja gotowa: $PWD (port $port)"
  ;;
start)
  port=$(cat vikunja.port)
  vikunja web --config config.yml > web.log 2>&1 < /dev/null &
  echo $! > vikunja.pid
  for _ in $(seq 100); do
    if curl -sf "http://127.0.0.1:$port/api/v1/info" > /dev/null; then
      echo "Vikunja działa: http://127.0.0.1:$port (PID $(cat vikunja.pid))"
      exit 0
    fi
    sleep 0.2
  done
  echo "Vikunja nie odpowiada po 20 s; dziennik:" >&2
  cat web.log >&2
  kill "$(cat vikunja.pid)" 2>/dev/null || true
  exit 1
  ;;
stop)
  if [ -f vikunja.pid ]; then
    kill "$(cat vikunja.pid)" 2>/dev/null || true
    rm -f vikunja.pid
  fi
  ;;
*)
  echo "nieznana akcja: $akcja" >&2
  exit 2
  ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
