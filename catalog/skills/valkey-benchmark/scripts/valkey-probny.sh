#!/bin/sh
# skill: valkey-benchmark
# danaco-id: danaco-id-0234
# program: valkey-benchmark
# plik: scripts/valkey-probny.sh
# Użycie: valkey-probny.sh start PORT [opcje valkey-server]
#         valkey-probny.sh stop PORT
# Instancja próbna Valkey w bieżącym katalogu: nasłuch tylko 127.0.0.1, bez migawek i AOF, demon
# z plikami valkey-PORT.pid i valkey-PORT.log. Opcje po PORT nadpisują te ustawienia.
akcja="$1"
port="$2"
[ -n "$port" ] || { echo "użycie: valkey-probny.sh start|stop PORT [opcje]" >&2; exit 2; }
shift 2
pid_plik="$PWD/valkey-$port.pid"
case "$akcja" in
  start)
    if ss -ltn | grep -q "[:.]$port "; then
      echo "BŁĄD: port $port jest zajęty" >&2
      exit 2
    fi
    valkey-server --port "$port" --bind 127.0.0.1 --dir "$PWD" --save '' --appendonly no \
      --daemonize yes --pidfile "$pid_plik" --logfile "$PWD/valkey-$port.log" "$@" || exit 1
    for _ in $(seq 1 50); do
      valkey-cli -p "$port" ping 2>&1 | grep -q -e PONG -e NOAUTH && exit 0
      sleep 0.1
    done
    echo "BŁĄD: Valkey nie odpowiada na porcie $port; dziennik: $PWD/valkey-$port.log" >&2
    exit 1
    ;;
  stop)
    [ -r "$pid_plik" ] || exit 0
    pid="$(cat "$pid_plik")"
    kill "$pid" 2> /dev/null
    for _ in $(seq 1 50); do
      kill -0 "$pid" 2> /dev/null || exit 0
      sleep 0.1
    done
    echo "BŁĄD: proces $pid nadal działa" >&2
    exit 1
    ;;
  *)
    echo "użycie: valkey-probny.sh start|stop PORT [opcje]" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `valkey-benchmark` · danaco-id-0234 · plik `scripts/valkey-probny.sh`
