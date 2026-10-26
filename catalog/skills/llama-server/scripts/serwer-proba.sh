#!/bin/sh
# skill: llama-server
# danaco-id: danaco-id-0040
# program: llama-server
# plik: scripts/serwer-proba.sh
# Użycie: serwer-proba.sh start PORT MODEL.gguf [opcje llama-server] | stop PORT
# Uruchamia llama-server w tle na 127.0.0.1:PORT z nice -n 10 i 4 wątkami, dziennik w
# ./llama-server-PORT.log, PID w ./llama-server-PORT.pid; czeka do 240 s na /health i kończy się
# kodem 1, gdy serwer padnie wcześniej (np. błąd wczytania modelu).
set -e
akcja="$1"
port="$2"
pidplik="$PWD/llama-server-$port.pid"
case "$akcja" in
  start)
    model="$3"
    shift 3
    nice -n 10 llama-server -m "$model" --host 127.0.0.1 --port "$port" -t 4 --no-webui "$@" \
      > "$PWD/llama-server-$port.log" 2>&1 &
    echo $! > "$pidplik"
    python3 - "$port" "$(cat "$pidplik")" <<'KONIEC'
import os, sys, time, urllib.request
port, pid = sys.argv[1], int(sys.argv[2])
for _ in range(480):
    try:
        os.kill(pid, 0)
    except OSError:
        sys.exit("llama-server zakończył się przed startem; zobacz dziennik llama-server-" + port + ".log")
    try:
        if urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2).status == 200:
            sys.exit(0)
    except OSError:
        pass
    time.sleep(0.5)
sys.exit("llama-server nie odpowiedział na /health w 240 s")
KONIEC
    ;;
  stop)
    [ -r "$pidplik" ] || exit 0
    kill "$(cat "$pidplik")" 2> /dev/null || true
    rm "$pidplik"
    ;;
  *)
    echo "użycie: serwer-proba.sh start PORT MODEL [opcje] | stop PORT" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `llama-server` · danaco-id-0040 · plik `scripts/serwer-proba.sh`
