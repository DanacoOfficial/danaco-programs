#!/usr/bin/env bash
# skill: k6
# danaco-id: danaco-id-1030
# program: k6
# plik: scripts/uruchom-k6.sh
# Uruchamia lokalny serwer HTTP na 127.0.0.1 (losowy port), czeka na jego gotowość,
# wykonuje przeciw niemu scenariusz k6 (zmienna CEL wskazuje adres), zatrzymuje serwer
# i zwraca kod wyjścia k6 (99 oznacza przekroczony próg). Argument: plik scenariusza.
set -u
scen="${1:?podaj plik scenariusza k6}"
port=$(( 20000 + RANDOM % 20000 ))
python3 -m http.server "$port" --bind 127.0.0.1 >/dev/null 2>&1 &
srv=$!
for _ in $(seq 1 40); do curl -sf -o /dev/null "http://127.0.0.1:$port/" && break; sleep 0.2; done
k6 run --vus 2 --duration 2s -e CEL="http://127.0.0.1:$port/" "$scen"
kod=$?
kill "$srv" 2>/dev/null || true
exit "$kod"
# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `k6` · danaco-id-1030 · plik `scripts/uruchom-k6.sh`
