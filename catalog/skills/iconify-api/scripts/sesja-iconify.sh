#!/bin/sh
# skill: iconify-api · danaco-id: danaco-id-0571 · program: iconify-api · plik: scripts/sesja-iconify.sh
# Uruchamia iconify-api na wolnym porcie 127.0.0.1, czeka na gotowość, wykonuje polecenie
# z adresem serwera w zmiennej IKONY i zawsze zatrzymuje serwer (także po błędzie polecenia).
# Użycie: sesja-iconify.sh 'curl -s "$IKONY/search?query=home&prefixes=lucide"'
set -u
[ $# -ge 1 ] || { echo "użycie: $0 'polecenie korzystające z \$IKONY'" >&2; exit 2; }
KATALOG="${ICONIFY_API_KATALOG:-${TMPDIR:-/tmp}/iconify-api}"
PORT="$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()')"
LOG="$KATALOG.log"
ICONIFY_API_KATALOG="$KATALOG" nice -n 10 iconify-api "$PORT" > "$LOG" 2>&1 &
PID=$!
trap 'kill "$PID" 2>/dev/null; wait "$PID" 2>/dev/null' EXIT INT TERM
IKONY="http://127.0.0.1:$PORT"
proby=0
until curl -sf -m 2 "$IKONY/collections" > /dev/null; do
  proby=$((proby + 1))
  if [ "$proby" -ge 120 ] || ! kill -0 "$PID" 2>/dev/null; then
    echo "iconify-api nie wystartował (dziennik: $LOG)" >&2
    exit 1
  fi
  sleep 0.5
done
export IKONY
sh -c "$1"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `iconify-api` · danaco-id-0571 · plik `scripts/sesja-iconify.sh`
