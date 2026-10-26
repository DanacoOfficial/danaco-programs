#!/bin/sh
# skill: unoconvert · danaco-id: danaco-id-0466 · program: unoconvert · plik: scripts/serwer-uno.sh
# Uruchamia i zatrzymuje własny unoserver na wolnych portach z profilem LibreOffice w podanym katalogu.
# start: wypisuje port XML-RPC dla unoconvert (zapisany też w KATALOG/port) po faktycznej gotowości;
# stop: kończy unoserver i jego soffice po zapisanych PID, bez pkill.
set -eu
polecenie="${1:?użycie: serwer-uno.sh start|stop KATALOG}"
katalog="${2:?użycie: serwer-uno.sh start|stop KATALOG}"
mkdir -p "$katalog"; katalog=$(cd "$katalog" && pwd)
wolny_port() { python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'; }
case "$polecenie" in
start)
  port=$(wolny_port); uno_port=$(wolny_port)
  unoserver --interface 127.0.0.1 --port "$port" --uno-port "$uno_port" \
    --user-installation "$katalog/profil" --libreoffice-pid-file "$katalog/soffice.pid" \
    > "$katalog/unoserver.log" 2>&1 &
  echo $! > "$katalog/unoserver.pid"; echo "$port" > "$katalog/port"
  i=0
  until grep -q 'Server PID' "$katalog/unoserver.log" 2>/dev/null && ss -ltn | grep -q "127.0.0.1:$port "; do
    i=$((i + 1)); [ "$i" -le 120 ] || { echo "unoserver nie wystartował, log: $katalog/unoserver.log" >&2; exit 1; }
    sleep 0.5
  done
  echo "$port" ;;
stop)
  # unoserver na SIGTERM prosi LibreOffice o zakończenie, ale oosplash potrafi zawisnąć
  # z martwym soffice.bin — po 10 s dobijamy go, wtedy unoserver kończy się sam.
  pid_uno=$(cat "$katalog/unoserver.pid" 2>/dev/null || true)
  pid_lo=$(cat "$katalog/soffice.pid" 2>/dev/null || true)
  [ -n "$pid_uno" ] && kill "$pid_uno" 2>/dev/null || true
  i=0
  while [ -n "$pid_uno" ] && kill -0 "$pid_uno" 2>/dev/null && [ "$i" -lt 20 ]; do sleep 0.5; i=$((i + 1)); done
  [ -n "$pid_lo" ] && kill -9 "$pid_lo" 2>/dev/null || true
  i=0
  while [ -n "$pid_uno" ] && kill -0 "$pid_uno" 2>/dev/null && [ "$i" -lt 20 ]; do sleep 0.5; i=$((i + 1)); done
  [ -n "$pid_uno" ] && kill -9 "$pid_uno" 2>/dev/null || true
  echo zatrzymany ;;
*) echo "nieznane polecenie: $polecenie" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `unoconvert` · danaco-id-0466 · plik `scripts/serwer-uno.sh`
