#!/bin/bash
# skill: fontra · danaco-id: danaco-id-0559 · program: fontra · plik: scripts/serwer-fontra.sh
# Uruchamia i zatrzymuje edytor Fontra jako lokalny serwer HTTP dla człowieka: serwer-fontra.sh start KATALOG_LUB_PLIK [PORT] [--read-only] | stop PORT | stan.
# Nasłuch tylko na 127.0.0.1 (dostęp przez tunel SSH), port z zakresu 20000-29999, PID w katalogu tymczasowym; start kończy się kodem 0 po odpowiedzi HTTP 200.
set -uo pipefail
stan_dir=${TMPDIR:-/tmp}/fontra-serwery
mkdir -p "$stan_dir"
wolny_port() {
  python3 - <<'PY'
import random, socket
for _ in range(50):
    p = random.randint(20000, 29999)
    with socket.socket() as s:
        if s.connect_ex(("127.0.0.1", p)) != 0:
            print(p)
            break
PY
}
odpowiedz() {
  python3 - "$1" <<'PY'
import sys, urllib.request
try:
    print(urllib.request.urlopen(f"http://127.0.0.1:{sys.argv[1]}/", timeout=3).status)
except Exception:
    print(0)
PY
}
polecenie=${1:-stan}
case $polecenie in
  start)
    cel=${2:?użycie: serwer-fontra.sh start KATALOG_LUB_PLIK [PORT] [--read-only]}
    [ -e "$cel" ] || { echo "BŁĄD: brak $cel" >&2; exit 2; }
    port=${3:-}
    [[ $port == --* ]] && port=""
    [ -n "$port" ] || port=$(wolny_port)
    dodatki=()
    [[ " $* " == *" --read-only "* ]] && dodatki+=(--read-only)
    nohup fontra --host 127.0.0.1 --http-port "$port" filesystem "${dodatki[@]}" "$(readlink -f "$cel")" > "$stan_dir/$port.log" 2>&1 &
    pid=$!
    echo "$pid" > "$stan_dir/$port.pid"
    for _ in $(seq 1 20); do
      [ "$(odpowiedz "$port")" = "200" ] && { echo "OK http://127.0.0.1:$port/ (PID $pid)"; echo "tunel: ssh -L $port:127.0.0.1:$port $(whoami)@danaco-nexus"; exit 0; }
      kill -0 "$pid" 2> /dev/null || break
      sleep 1
    done
    echo "BŁĄD: serwer nie odpowiada na porcie $port; log: $stan_dir/$port.log" >&2
    kill "$pid" 2> /dev/null
    exit 1
    ;;
  stop)
    port=${2:?użycie: serwer-fontra.sh stop PORT}
    [ -f "$stan_dir/$port.pid" ] || { echo "BŁĄD: nie ma zapisanego PID dla portu $port" >&2; exit 2; }
    kill "$(cat "$stan_dir/$port.pid")" 2> /dev/null && echo "zatrzymano serwer na porcie $port" || echo "serwer na porcie $port już nie działa"
    rm -f "$stan_dir/$port.pid"
    ;;
  stan)
    for plik in "$stan_dir"/*.pid; do
      [ -f "$plik" ] || continue
      port=$(basename "$plik" .pid)
      if kill -0 "$(cat "$plik")" 2> /dev/null; then echo "działa: port $port, PID $(cat "$plik")"; else echo "nie działa: port $port"; fi
    done
    ;;
  *) echo "użycie: serwer-fontra.sh start|stop|stan" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
