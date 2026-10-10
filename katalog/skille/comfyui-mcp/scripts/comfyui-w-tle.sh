#!/usr/bin/env bash
# skill: comfyui-mcp
# danaco-id: danaco-id-0033
# program: comfyui-mcp
# plik: scripts/comfyui-w-tle.sh
set -uo pipefail
# Użycie: comfyui-w-tle.sh start KATALOG PORT | stop KATALOG
TRYB=${1:?start albo stop}
KATALOG=$(mkdir -p "${2:?katalog}" && cd "$2" && pwd)
if [ "$TRYB" = stop ]; then
  [ -f "$KATALOG/comfyui.pid" ] && kill "$(cat "$KATALOG/comfyui.pid")" 2>/dev/null
  echo "zatrzymano"
  exit 0
fi
PORT=${3:?port}
OMP_NUM_THREADS=${WATKI:-8} COMFYUI_KATALOG="$KATALOG" nice -n 10 comfyui --port "$PORT" > "$KATALOG/comfyui.log" 2>&1 &
echo $! > "$KATALOG/comfyui.pid"
for _ in $(seq 1 120); do
  if curl -sf "http://127.0.0.1:$PORT/system_stats" > /dev/null; then
    echo "gotowy: http://127.0.0.1:$PORT"
    exit 0
  fi
  sleep 2
done
echo "ComfyUI nie wystartował, zobacz $KATALOG/comfyui.log"
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `comfyui-mcp` · danaco-id-0033 · plik `scripts/comfyui-w-tle.sh`
