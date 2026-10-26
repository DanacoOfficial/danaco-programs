#!/usr/bin/env bash
# skill: appium
# danaco-id: danaco-id-1001
# program: appium
# plik: scripts/serwer-appium.sh
# Zarządza serwerem Appium na pętli zwrotnej: start na wolnym porcie, próba sesji przez curl, zatrzymanie.
# Użycie:
#   serwer-appium.sh start                  drukuje wiersze "port: N" i "pid: N" (log w $TMPDIR/appium-PORT.log)
#   serwer-appium.sh sesja PORT 'JSON_ALWAYSMATCH'   próbuje utworzyć sesję i drukuje komunikat błędu lub identyfikator
#   serwer-appium.sh stop PID               zatrzymuje serwer uruchomiony przez "start"
# Kod wyjścia: 0 sukces, 1 serwer nie wystartował, 2 błąd użycia.
set -uo pipefail

polecenie=${1:-}

case "$polecenie" in
  start)
    port=$((26000 + RANDOM % 3000))
    log="${TMPDIR:-/tmp}/appium-$port.log"
    nohup nice -n 10 appium server --address 127.0.0.1 --port "$port" --log-level info > "$log" 2>&1 &
    pid=$!
    for _ in $(seq 1 60); do
      if curl -sf "http://127.0.0.1:$port/status" > /dev/null; then
        echo "port: $port"
        echo "pid: $pid"
        echo "log: $log"
        exit 0
      fi
      sleep 0.5
    done
    kill "$pid" 2> /dev/null || true
    echo "BŁĄD: serwer nie odpowiedział na /status; zobacz $log" >&2
    exit 1
    ;;
  sesja)
    if [ "$#" -ne 3 ]; then
      echo "BŁĄD: użycie: serwer-appium.sh sesja PORT 'JSON_ALWAYSMATCH'" >&2
      exit 2
    fi
    odpowiedz=$(curl -s -m 90 -X POST "http://127.0.0.1:$2/session" -H 'Content-Type: application/json' \
      -d "{\"capabilities\":{\"alwaysMatch\":$3}}")
    printf '%s' "$odpowiedz" | jq -r '.value.message // .value.sessionId // .'
    ;;
  stop)
    if [ "$#" -ne 2 ]; then
      echo "BŁĄD: użycie: serwer-appium.sh stop PID" >&2
      exit 2
    fi
    kill "$2" 2> /dev/null || true
    echo "serwer zatrzymany"
    ;;
  *)
    echo "BŁĄD: polecenie to start, sesja albo stop" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `appium` · danaco-id-1001 · plik `scripts/serwer-appium.sh`
