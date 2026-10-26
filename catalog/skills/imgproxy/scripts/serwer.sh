#!/bin/bash
# skill: imgproxy
# danaco-id: danaco-id-0971
# program: imgproxy
# plik: scripts/serwer.sh
# Serwer imgproxy na czas zadania: wolny port na 127.0.0.1, czekanie na /health, sprzątanie.
#   serwer.sh start KATALOG_ZDJEC   - zapisuje .imgproxy.port, .imgproxy.pid, .imgproxy.log w bieżącym katalogu
#   serwer.sh stop                  - zatrzymuje serwer i sprawdza, że port jest wolny
# Pozostałe IMGPROXY_* (KEY, SALT, AUTO_AVIF, WATERMARK_PATH) przekaż w środowisku wywołania.
set -euo pipefail
case "${1:-}" in
  start)
    zrodlo=$(realpath "${2:?podaj katalog zdjęć}")
    port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
    IMGPROXY_BIND="127.0.0.1:$port" IMGPROXY_LOCAL_FILESYSTEM_ROOT="$zrodlo" \
      nohup nice -n 10 imgproxy > .imgproxy.log 2>&1 &
    echo $! > .imgproxy.pid
    echo "$port" > .imgproxy.port
    for _ in $(seq 100); do
      if curl -sf "http://127.0.0.1:$port/health" >/dev/null; then
        echo "imgproxy gotowy: http://127.0.0.1:$port"
        exit 0
      fi
      sleep 0.1
    done
    echo "imgproxy nie wstał, log: .imgproxy.log" >&2
    exit 1
    ;;
  stop)
    pid=$(cat .imgproxy.pid); port=$(cat .imgproxy.port)
    kill "$pid" 2>/dev/null || true
    for _ in $(seq 50); do kill -0 "$pid" 2>/dev/null || break; sleep 0.1; done
    if curl -s -m 2 "http://127.0.0.1:$port/health" >/dev/null; then
      echo "port $port nadal odpowiada" >&2
      exit 1
    fi
    echo "imgproxy zatrzymany"
    ;;
  *)
    echo "użycie: serwer.sh start KATALOG | stop" >&2
    exit 2
    ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `imgproxy` · danaco-id-0971 · plik `scripts/serwer.sh`
