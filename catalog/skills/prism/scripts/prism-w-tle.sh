#!/bin/bash
# skill: prism
# danaco-id: danaco-id-1047
# program: prism
# plik: scripts/prism-w-tle.sh
# Uruchamia prism (mock albo proxy) w tle, czeka na „Prism is listening” i wypisuje PID.
# Użycie: PID=$(prism-w-tle.sh mock api.yaml -h 127.0.0.1 -p PORT)   log: prism-<PORT>.log
# Zatrzymanie: kill "$PID". Kod 1, gdy serwer nie wstał w 30 s (log zostaje do diagnozy).
set -euo pipefail
port=$(printf '%s\n' "$@" | grep -A1 -x -e '-p' -e '--port' | tail -n 1)
log="prism-${port:-4010}.log"
prism "$@" >"$log" 2>&1 &
pid=$!
for _ in $(seq 150); do
  if grep -q 'Prism is listening' "$log"; then echo "$pid"; exit 0; fi
  kill -0 "$pid" 2>/dev/null || break
  sleep 0.2
done
kill "$pid" 2>/dev/null || true
cat "$log" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `prism` · danaco-id-1047 · plik `scripts/prism-w-tle.sh`
