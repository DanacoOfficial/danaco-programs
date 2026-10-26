#!/usr/bin/env bash
# skill: cf-wrangler
# danaco-id: danaco-id-0256
# program: cf-wrangler
# plik: scripts/serwer-dev.sh
# Lokalny serwer Workera z cf-wrangler dev w bieżącym katalogu projektu (z cloudflare.config.ts).
#   serwer-dev.sh start [--mode TRYB]   wolny port na 127.0.0.1, czeka na „Ready on”, zapisuje dev.pid i dev.port
#   serwer-dev.sh stop                  SIGINT do procesu z dev.pid (zamyka też workerd), czeka na koniec
# Zatrzymanie po PID, bo pkill -f ze wzorcem trafia we własną powłokę i w serwery innych agentów.
set -euo pipefail
tu="$(cd "$(dirname "$0")" && pwd)"
case "${1:?podaj start albo stop}" in
  start)
    shift
    [ -f cloudflare.config.ts ] || { echo "brak cloudflare.config.ts w $PWD" >&2; exit 2; }
    port=$(python3 "$tu/wolny-port.py")
    cf-wrangler dev --local --host 127.0.0.1 --port "$port" "$@" > dev.log 2>&1 &
    echo $! > dev.pid
    echo "$port" > dev.port
    for _ in $(seq 1 120); do
      grep -q "Ready on" dev.log 2> /dev/null && { echo "Worker gotowy: http://127.0.0.1:$port"; exit 0; }
      kill -0 "$(cat dev.pid)" 2> /dev/null || { echo "cf-wrangler zakończył się:" >&2; tail -5 dev.log >&2; exit 1; }
      sleep 0.5
    done
    echo "brak gotowości po 60 s" >&2
    exit 1
    ;;
  stop)
    [ -f dev.pid ] || exit 0
    pid=$(cat dev.pid)
    kill -INT "$pid" 2> /dev/null || true
    for _ in $(seq 1 20); do
      kill -0 "$pid" 2> /dev/null || break
      sleep 0.25
    done
    echo "zatrzymano"
    ;;
  *)
    echo "użycie: $0 start [--mode TRYB] | stop" >&2
    exit 2
    ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cf-wrangler` · danaco-id-0256 · plik `scripts/serwer-dev.sh`
