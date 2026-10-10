#!/usr/bin/env bash
# skill: sd-cpp-serwer
# danaco-id: danaco-id-0048
# program: sd-cpp-serwer
# plik: scripts/serwer.sh
set -uo pipefail
# Użycie: serwer.sh start PORT [opcje modelu…] | stop
# Bez opcji modelu startuje Z-Image-Turbo GGUF; PID i dziennik w bieżącym katalogu.
M=/danaco-nexus/danaco-programs/modele/obraz
TRYB=${1:?start albo stop}
if [ "$TRYB" = stop ]; then
  [ -f serwer.pid ] && kill "$(cat serwer.pid)" 2>/dev/null
  echo "zatrzymano"
  exit 0
fi
PORT=${2:?port}
shift 2
if [ $# -eq 0 ]; then
  set -- --diffusion-model "$M/z-image-turbo/z_image_turbo-Q8_0.gguf" --vae "$M/vae-flux/split_files/vae/ae.safetensors" \
    --llm "$M/enkodery/Qwen3-4B-Q8_0.gguf"
fi
nice -n 10 sd-cpp-serwer "$@" --diffusion-fa -t "${WATKI:-8}" --listen-ip 127.0.0.1 --listen-port "$PORT" > serwer.log 2>&1 &
echo $! > serwer.pid
for _ in $(seq 1 120); do
  if curl -sf "http://127.0.0.1:$PORT/v1/models" > /dev/null; then
    echo "gotowy: http://127.0.0.1:$PORT"
    exit 0
  fi
  sleep 1
done
echo "serwer nie wystartował, zobacz serwer.log"
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sd-cpp-serwer` · danaco-id-0048 · plik `scripts/serwer.sh`
