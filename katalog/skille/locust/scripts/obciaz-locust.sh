#!/usr/bin/env bash
# skill: locust
# danaco-id: danaco-id-1036
# program: locust
# plik: scripts/obciaz-locust.sh
# Startuje lokalny serwer HTTP na 127.0.0.1 (losowy port), czeka na gotowość,
# uruchamia locust w trybie --headless na pliku locustfile.py z katalogu bieżącego
# przeciw temu serwerowi (3 użytkowników, 3 s) i zatrzymuje serwer. Dodatkowe
# argumenty (np. --csv prefiks) przekazuje do locust.
set -u
port=$(( 20000 + RANDOM % 20000 ))
python3 -m http.server "$port" --bind 127.0.0.1 >/dev/null 2>&1 &
srv=$!
for _ in $(seq 1 40); do curl -sf -o /dev/null "http://127.0.0.1:$port/" && break; sleep 0.2; done
locust -f locustfile.py --headless -u 3 -r 3 -t 3s -H "http://127.0.0.1:$port" --only-summary "$@"
kod=$?
kill "$srv" 2>/dev/null || true
exit "$kod"
# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `locust` · danaco-id-1036 · plik `scripts/obciaz-locust.sh`
