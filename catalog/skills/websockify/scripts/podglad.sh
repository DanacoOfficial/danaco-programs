#!/usr/bin/env bash
# skill: websockify
# danaco-id: danaco-id-0363
# program: websockify
# plik: scripts/podglad.sh
# Podgląd ekranu w przeglądarce: własny Xvfb + x11vnc (hasło losowe) + websockify z noVNC, wszystko na 127.0.0.1.
#   podglad.sh start [SZERxWYSxGLEBIA]   wypisuje katalog sesji, adres VNC, hasło i adres noVNC
#   podglad.sh stop KATALOG              zatrzymuje procesy z KATALOG/pids i usuwa katalog
# PID-y trafiają do pliku od razu po starcie, bo na współdzielonym koncie nie wolno zabijać procesów po nazwie.
set -eu
: "${TMPDIR:=/danaco-nexus/danaco-cache/accounts/$(id -un)/tmp}"
tu="$(cd "$(dirname "$0")" && pwd)"
case "${1:-}" in
  start)
    # shellcheck source=ekran.sh
    . "$tu/ekran.sh" "${2:-1280x800x24}" > /dev/null
    d="$EKRAN_KATALOG"
    echo "$EKRAN_PID" > "$d/pids"
    haslo=$(tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 8 || true)
    x11vnc -storepasswd "$haslo" "$d/vnc.pass" > /dev/null 2>&1
    pv=$(python3 "$tu/wolny-port.py")
    x11vnc -display "$DISPLAY" -auth "$XAUTHORITY" -localhost -rfbport "$pv" -rfbportv6 -1 \
      -rfbauth "$d/vnc.pass" -forever -shared -o "$d/x11vnc.log" > /dev/null 2>&1 &
    echo $! >> "$d/pids"
    pw=$(python3 "$tu/wolny-port.py")
    websockify --web /usr/share/novnc "127.0.0.1:$pw" "127.0.0.1:$pv" > "$d/websockify.log" 2>&1 &
    echo $! >> "$d/pids"
    for _ in $(seq 100); do
      grep -q "Listen on" "$d/websockify.log" 2> /dev/null && grep -q "Listening for VNC" "$d/x11vnc.log" 2> /dev/null && break
      sleep 0.2
    done
    printf 'export DISPLAY=%s XAUTHORITY=%s\n' "$DISPLAY" "$XAUTHORITY" > "$d/env.sh"
    printf 'PORT_VNC=%s\nPORT_WS=%s\n' "$pv" "$pw" > "$d/porty"
    echo "katalog: $d"
    echo "ekran:   . $d/env.sh"
    echo "VNC:     127.0.0.1::$pv hasło $haslo"
    echo "noVNC:   http://127.0.0.1:$pw/vnc.html?autoconnect=1&resize=scale"
    ;;
  stop)
    [ -f "${2:?podaj katalog sesji}/pids" ] && xargs -r kill < "$2/pids" 2> /dev/null || true
    sleep 0.5
    rm -r "$2" 2> /dev/null || true
    echo "zatrzymano"
    ;;
  *)
    echo "użycie: $0 start [ROZMIAR] | stop KATALOG" >&2
    exit 2
    ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `websockify` · danaco-id-0363 · plik `scripts/podglad.sh`
