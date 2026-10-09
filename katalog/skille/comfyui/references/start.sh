#!/bin/sh
# start.sh PORT KATALOG – serwer ComfyUI w tle z katalogami zadania
P=${1:-8188}; K=${2:-$PWD}; mkdir -p "$K" && K=$(cd "$K" && pwd)   # ścieżka bezwzględna: nakładka robi cd do programu
# nakładka bin/comfyui zakłada output/temp/input/user i bazę user/comfyui.db w COMFYUI_KATALOG
COMFYUI_KATALOG="$K" nice -n 19 ionice -c3 /danaco-nexus/danaco-programs/bin/comfyui --port "$P" > "$K/server.log" 2>&1 &
echo $! > "$K/server.pid"
t0=$(date +%s); until curl -s -m 2 "127.0.0.1:$P/system_stats" >/dev/null; do sleep 1; [ $(( $(date +%s) - t0 )) -gt 180 ] && { echo "nie wystartował"; exit 1; }; done
echo "gotowy po $(( $(date +%s) - t0 )) s, PID $(cat "$K/server.pid")"
