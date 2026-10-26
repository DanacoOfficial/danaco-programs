#!/usr/bin/env bash
# skill: transformers
# danaco-id: danaco-id-0051
# program: transformers
# plik: scripts/serwuj-i-zapytaj.sh
set -uo pipefail
MODEL=${1:?model}
PYTANIE=${2:?pytanie}
PORT=${PORT:-$((18000 + RANDOM % 1000))}
TOKENY=${TOKENY:-40}
OMP_NUM_THREADS=${OMP_NUM_THREADS:-4} nice -n 10 transformers serve "$MODEL" --port "$PORT" --device cpu > serwer.log 2>&1 &
PID=$!
trap 'kill "$PID" 2>/dev/null' EXIT
for _ in $(seq 1 90); do
  curl -sf "http://localhost:$PORT/v1/models" > /dev/null && break
  sleep 2
done
curl -sf "http://localhost:$PORT/v1/models" > /dev/null || { echo "serwer nie wystartował, zobacz serwer.log"; exit 1; }
ZAPYTANIE=$(python3 -c 'import json, sys; print(json.dumps({"model": sys.argv[1], "max_tokens": int(sys.argv[3]), "messages": [{"role": "user", "content": sys.argv[2]}]}))' "$MODEL" "$PYTANIE" "$TOKENY")
curl -sf "http://localhost:$PORT/v1/chat/completions" -H 'Content-Type: application/json' -d "$ZAPYTANIE" > odpowiedz.json
python3 -c 'import json; o = json.load(open("odpowiedz.json")); print("odpowiedz:", o["choices"][0]["message"]["content"]); print("tokeny:", o["usage"]["completion_tokens"])'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `transformers` · danaco-id-0051 · plik `scripts/serwuj-i-zapytaj.sh`
