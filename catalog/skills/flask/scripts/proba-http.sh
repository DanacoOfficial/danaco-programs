#!/usr/bin/env bash
# skill: flask
# danaco-id: danaco-id-1079
# program: flask
# plik: scripts/proba-http.sh
# Uruchamia aplikację Flask na wolnym porcie 127.0.0.1, odpytuje podane ścieżki i zatrzymuje serwer.
# Użycie: proba-http.sh MODUŁ ŚCIEŻKA [ŚCIEŻKA ...]   (MODUŁ jak w flask --app)
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: proba-http.sh MODUŁ ŚCIEŻKA..." >&2; exit 2; }
modul=$1; shift
port=$(python3 -c "import socket;s=socket.socket();s.bind(('127.0.0.1',0));print(s.getsockname()[1])")
log=$(mktemp)
timeout 60 flask --app "$modul" run --host 127.0.0.1 --port "$port" --no-reload >"$log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; rm -f "$log"' EXIT
for _ in $(seq 1 50); do
  curl -s -o /dev/null "http://127.0.0.1:$port/" && break
  kill -0 "$pid" 2>/dev/null || { cat "$log" >&2; echo "serwer nie wystartował" >&2; exit 1; }
  sleep 0.2
done
for sciezka in "$@"; do
  kod=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$port$sciezka")
  echo "$kod $sciezka"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flask` · danaco-id-1079 · plik `scripts/proba-http.sh`
