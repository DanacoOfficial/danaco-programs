#!/bin/bash
# skill: unlighthouse-ci
# danaco-id: danaco-id-1058
# program: unlighthouse-ci
# plik: scripts/serwuj-katalog.sh
# Serwuje katalog statyczny na 127.0.0.1 i losowym porcie powyżej 20000; wypisuje „PORT PID”.
# Użycie: read PORT PID < <(serwuj-katalog.sh KATALOG); ...; kill "$PID"
set -euo pipefail
kat=${1:-.}
for _ in 1 2 3 4 5; do
  port=$(( 20000 + RANDOM % 20000 ))
  python3 -m http.server "$port" --bind 127.0.0.1 --directory "$kat" >/dev/null 2>&1 &
  pid=$!
  for _ in $(seq 25); do
    if curl -s -o /dev/null "http://127.0.0.1:$port/"; then echo "$port $pid"; exit 0; fi
    kill -0 "$pid" 2>/dev/null || break
    sleep 0.2
  done
  kill "$pid" 2>/dev/null || true
done
echo "nie udało się uruchomić serwera testowego" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `unlighthouse-ci` · danaco-id-1058 · plik `scripts/serwuj-katalog.sh`
