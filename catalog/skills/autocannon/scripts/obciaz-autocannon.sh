#!/usr/bin/env bash
# skill: autocannon
# danaco-id: danaco-id-1002
# program: autocannon
# plik: scripts/obciaz-autocannon.sh
# Uruchamia lokalny serwer HTTP na 127.0.0.1 (losowy port), czeka na gotowość,
# wykonuje autocannon z podanymi argumentami przeciw temu serwerowi i zatrzymuje go.
# Argumenty przekazywane są do autocannon; adres dokleja skrypt.
set -u
port=$(( 20000 + RANDOM % 20000 ))
python3 -m http.server "$port" --bind 127.0.0.1 >/dev/null 2>&1 &
srv=$!
for _ in $(seq 1 40); do curl -sf -o /dev/null "http://127.0.0.1:$port/" && break; sleep 0.2; done
autocannon "$@" "http://127.0.0.1:$port/"
kod=$?
kill "$srv" 2>/dev/null || true
exit "$kod"
# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `autocannon` · danaco-id-1002 · plik `scripts/obciaz-autocannon.sh`
