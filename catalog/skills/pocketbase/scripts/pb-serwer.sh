#!/bin/bash
# skill: pocketbase · danaco-id: danaco-id-1097 · program: pocketbase · plik: scripts/pb-serwer.sh
# Start i stop PocketBase w tle na wolnym porcie 127.0.0.1; stan w plikach pb.port, pb.pid i pb.log katalogu projektu.
set -eu
akcja="${1:?użycie: pb-serwer.sh start|stop <katalog-projektu>}"
projekt="${2:-.}"
cd "$projekt"
case "$akcja" in
start)
  port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
  opcje=(--dir ./pb_data --http "127.0.0.1:$port")
  [ -d pb_migrations ] && opcje+=(--migrationsDir ./pb_migrations)
  [ -d pb_hooks ] && opcje+=(--hooksDir ./pb_hooks)
  pocketbase serve "${opcje[@]}" > pb.log 2>&1 < /dev/null &
  echo $! > pb.pid
  echo "$port" > pb.port
  for _ in $(seq 100); do
    if curl -sf "http://127.0.0.1:$port/api/health" > /dev/null; then
      echo "PocketBase działa: http://127.0.0.1:$port (PID $(cat pb.pid))"
      exit 0
    fi
    sleep 0.2
  done
  echo "PocketBase nie odpowiada po 20 s; dziennik:" >&2
  cat pb.log >&2
  kill "$(cat pb.pid)" 2>/dev/null || true
  exit 1
  ;;
stop)
  if [ -f pb.pid ]; then
    kill "$(cat pb.pid)" 2>/dev/null || true
    rm -f pb.pid pb.port
  fi
  ;;
*)
  echo "nieznana akcja: $akcja" >&2
  exit 2
  ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
