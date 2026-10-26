#!/bin/sh
# skill: chrome-debug
# danaco-id: danaco-id-1066
# program: chrome-debug
# plik: scripts/cdp-chrome.sh
# start [flagi Chrome]: chrome-debug w tle bez okna, czeka na port CDP i wypisuje go.
# stop PORT: zamyka ten Chrome i usuwa jego profil tymczasowy $TMPDIR/lighthouse.*.
# Zabicie samego chrome-debug zostawia Chrome, a bez --port w wierszu Chrome jest tylko port 0, dlatego
# przeglądarkę wskazują chrome.pid i DevToolsActivePort (albo --remote-debugging-port) z profilu chrome-launchera.
set -eu
baza="${TMPDIR:-/tmp}"
polecenie="${1:-}"
[ $# -gt 0 ] && shift
case "$polecenie" in
start)
  dziennik=$(mktemp "$baza/chrome-debug.XXXXXX")
  env -u DISPLAY nohup chrome-debug --headless=new --no-sandbox "$@" >"$dziennik" 2>&1 </dev/null &
  port=""
  for _ in $(seq 1 80); do
    port=$(sed -n 's/.*debugging port: \([0-9][0-9]*\).*/\1/p' "$dziennik")
    [ -n "$port" ] && curl -sf "http://127.0.0.1:$port/json/version" >/dev/null && break
    sleep 0.25
  done
  if [ -z "$port" ]; then
    echo "chrome-debug nie wystawił portu CDP; dziennik: $dziennik" >&2
    exit 1
  fi
  rm "$dziennik"
  echo "$port"
  ;;
stop)
  port="${1:?użycie: cdp-chrome.sh stop PORT}"
  for profil in "$baza"/lighthouse.*; do
    pid=$(cat "$profil/chrome.pid" 2>/dev/null || true)
    [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null || continue
    if [ "$(head -n 1 "$profil/DevToolsActivePort" 2>/dev/null)" != "$port" ] &&
      ! { tr '\0' ' ' <"/proc/$pid/cmdline"; } 2>/dev/null | grep -q -- "--remote-debugging-port=$port "; then
      continue
    fi
    if kill "$pid" 2>/dev/null; then
      for _ in $(seq 1 40); do
        kill -0 "$pid" 2>/dev/null || break
        sleep 0.25
      done
    fi
    rm -r "$profil"
    echo "zamknięto Chrome z portem $port"
    exit 0
  done
  echo "brak Chrome z portem $port w $baza"
  ;;
*)
  echo "użycie: cdp-chrome.sh start [flagi Chrome] | stop PORT" >&2
  exit 2
  ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `chrome-debug` · danaco-id-1066 · plik `scripts/cdp-chrome.sh`
