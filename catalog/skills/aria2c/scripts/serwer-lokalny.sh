#!/bin/bash
# skill: aria2c
# danaco-id: danaco-id-0247
# program: aria2c
# plik: scripts/serwer-lokalny.sh
# Uruchamia w tle serwer HTTP (python3 -m http.server) na wolnym porcie 127.0.0.1 dla podanego
# katalogu i wypisuje przypisania PORT=… PID=… do wczytania przez eval.
# Użycie: eval "$(bash serwer-lokalny.sh KATALOG)"; … ; kill "$PID"
set -euo pipefail
katalog=${1:?podaj katalog}
dziennik=$(mktemp)
python3 -u -m http.server 0 --bind 127.0.0.1 --directory "$katalog" > "$dziennik" 2>&1 &
pid=$!
for _ in $(seq 1 50); do
  port=$(grep -o 'port [0-9]*' "$dziennik" | cut -d' ' -f2 || true)
  [ -n "$port" ] && break
  sleep 0.1
done
rm -f "$dziennik"
[ -n "${port:-}" ] || { kill "$pid"; echo "serwer nie wystartował" >&2; exit 1; }
echo "PORT=$port PID=$pid"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `aria2c` · danaco-id-0247 · plik `scripts/serwer-lokalny.sh`
