#!/bin/sh
# skill: trafilatura
# danaco-id: danaco-id-0227
# program: trafilatura
# plik: scripts/serwuj.sh
# Użycie: serwuj.sh KATALOG — uruchamia w tle python3 -m http.server na wolnym porcie 127.0.0.1
# i wypisuje "PORT PID". Zatrzymanie: kill PID (tylko własny proces, nie pkill po wzorcu).
set -e
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
python3 -m http.server "$port" --bind 127.0.0.1 -d "$1" >/dev/null 2>&1 &
pid=$!
for _ in 1 2 3 4 5 6 7 8 9 10; do
  python3 -c "import socket; socket.create_connection(('127.0.0.1', $port), 1)" 2>/dev/null && break
  sleep 0.3
done
echo "$port $pid"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `trafilatura` · danaco-id-0227 · plik `scripts/serwuj.sh`
