#!/usr/bin/env bash
# skill: x11vnc
# danaco-id: danaco-id-0368
# program: x11vnc
# plik: scripts/vnc.sh
# Serwer VNC dla bieżącego ekranu (DISPLAY, XAUTHORITY) tylko na 127.0.0.1, z hasłem losowym w pliku 0600.
#   vnc.sh start [opcje x11vnc]   np. -viewonly; tworzy w bieżącym katalogu vnc.env, vnc.haslo, vnc.pass, x11vnc.pid
#   vnc.sh stop                   zatrzymuje serwer po PID z x11vnc.pid
# Port przydziela jądro (wolny-port.py), więc nie zderza się z serwerami innych agentów.
set -euo pipefail
tu="$(cd "$(dirname "$0")" && pwd)"
case "${1:?podaj start albo stop}" in
  start)
    shift
    : "${DISPLAY:?brak DISPLAY - najpierw wczytaj ekran.sh}"
    (umask 077; tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 8 > vnc.haslo || true)
    x11vnc -storepasswd "$(cat vnc.haslo)" "$PWD/vnc.pass" > /dev/null 2>&1
    port=$(python3 "$tu/wolny-port.py")
    x11vnc -display "$DISPLAY" -auth "$XAUTHORITY" -localhost -rfbport "$port" -rfbportv6 -1 \
      -rfbauth "$PWD/vnc.pass" -forever -shared "$@" -o "$PWD/x11vnc.log" > /dev/null 2>&1 &
    echo $! > x11vnc.pid
    for _ in $(seq 1 100); do
      grep -q "Listening for VNC connections" x11vnc.log 2> /dev/null && break
      sleep 0.2
    done
    printf 'VNC_SERWER=127.0.0.1::%s\nVNC_PORT=%s\nVNC_HASLO_PLIK=%s/vnc.haslo\n' "$port" "$port" "$PWD" > vnc.env
    echo "x11vnc gotowy na 127.0.0.1:$port"
    ;;
  stop)
    if [ -f x11vnc.pid ]; then kill "$(cat x11vnc.pid)" 2> /dev/null || true; fi
    echo "x11vnc zatrzymany"
    ;;
  *)
    echo "użycie: $0 start [opcje x11vnc] | stop" >&2
    exit 2
    ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `x11vnc` · danaco-id-0368 · plik `scripts/vnc.sh`
