#!/bin/sh
# skill: lighthouse
# danaco-id: danaco-id-1034
# program: lighthouse
# plik: scripts/serwer-stron.sh
# Uruchamia serwer HTTP katalogu KATALOG na 127.0.0.1 na wolnym porcie, czeka na gotowość i wypisuje
# port. PID zapisuje w KATALOG/serwer.pid (zatrzymanie: kill "$(cat KATALOG/serwer.pid)").
# Użycie: serwer-stron.sh KATALOG
set -eu
K="${1:?podaj katalog}"
PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$K" > "$K/serwer.log" 2>&1 &
echo $! > "$K/serwer.pid"
i=0
until python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$PORT/', timeout=1)" 2>/dev/null; do
  i=$((i + 1)); [ "$i" -gt 50 ] && { echo "serwer nie wstał" >&2; exit 1; }; sleep 0.1
done
echo "$PORT"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lighthouse` · danaco-id-1034 · plik `scripts/serwer-stron.sh`
