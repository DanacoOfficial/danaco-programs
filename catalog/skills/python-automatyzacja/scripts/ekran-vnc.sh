#!/bin/sh
# skill: python-automatyzacja
# danaco-id: danaco-id-1050
# program: python-automatyzacja
# plik: scripts/ekran-vnc.sh
# Uruchamia prywatny ekran Xvfb (pierwszy wolny numer od :70, 800x600) i x11vnc tylko na 127.0.0.1
# na wolnym porcie, bez hasła (wyłącznie do prób lokalnych). Wypisuje port VNC; PID-y zapisuje
# w KATALOG/ekran.pid. Zatrzymanie: kill $(cat KATALOG/ekran.pid).
# Użycie: ekran-vnc.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K"
N=70
while [ -e "/tmp/.X11-unix/X$N" ] || [ -e "/tmp/.X$N-lock" ]; do N=$((N + 1)); done
Xvfb ":$N" -screen 0 800x600x24 -nolisten tcp > "$K/xvfb.log" 2>&1 &
echo $! > "$K/ekran.pid"
i=0
until [ -e "/tmp/.X11-unix/X$N" ]; do i=$((i + 1)); [ "$i" -gt 50 ] && { echo "Xvfb nie wstał" >&2; exit 1; }; sleep 0.1; done
PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
x11vnc -display ":$N" -localhost -rfbport "$PORT" -nopw -forever -quiet > "$K/x11vnc.log" 2>&1 &
echo $! >> "$K/ekran.pid"
i=0
until python3 -c "import socket; socket.create_connection(('127.0.0.1', $PORT), 1)" 2>/dev/null; do
  i=$((i + 1)); [ "$i" -gt 100 ] && { echo "x11vnc nie wstał" >&2; exit 1; }; sleep 0.1
done
echo "$PORT"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-automatyzacja` · danaco-id-1050 · plik `scripts/ekran-vnc.sh`
