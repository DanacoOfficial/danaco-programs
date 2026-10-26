#!/usr/bin/env bash
# skill: tiny-agents
# danaco-id: danaco-id-0049
# program: tiny-agents
# plik: scripts/proba-z-serwerem.sh
set -uo pipefail
MODEL=${1:-HuggingFaceTB/SmolLM2-135M-Instruct}
PYTANIE=${2:-What is the capital of France?}
LIMIT=${LIMIT:-30}
KATALOG=$(cd "$(dirname "$0")" && pwd)
PORT=${PORT:-$((18500 + RANDOM % 400))}
OMP_NUM_THREADS=${OMP_NUM_THREADS:-4} nice -n 10 transformers serve "$MODEL" --port "$PORT" --device cpu > serwer.log 2>&1 &
PID=$!
trap 'kill "$PID" 2>/dev/null' EXIT
for _ in $(seq 1 90); do
  curl -sf "http://127.0.0.1:$PORT/v1/models" > /dev/null && break
  sleep 2
done
python3 "$KATALOG/utworz-agent.py" --tryb lokalny --model "$MODEL" --port "$PORT" --wyjscie agent.json > /dev/null
printf '%s\n' "$PYTANIE" | HF_HUB_OFFLINE=0 timeout -k 5 "$LIMIT" tiny-agents run ./agent.json > agent.log 2>&1
echo "kod agenta: $? (124 = przerwany limitem czasu po odpowiedzi)"
head -n 3 agent.log

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tiny-agents` · danaco-id-0049 · plik `scripts/proba-z-serwerem.sh`
