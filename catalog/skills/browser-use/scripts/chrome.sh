#!/bin/sh
# skill: browser-use
# danaco-id: danaco-id-1064
# program: browser-use
# plik: scripts/chrome.sh
# Chrome dla browser-use: start PORT uruchamia przeglądarkę bez okna z portem CDP i czeka na odpowiedź, stop PORT zamyka ją i usuwa profil.
# Użycie: chrome.sh start PORT | chrome.sh stop PORT. Port wybieraj powyżej 20000 z puli zadania.
set -eu
baza="${TMPDIR:-/tmp}"
polecenie="${1:-}"
port="${2:?użycie: chrome.sh start|stop PORT}"
case "$polecenie" in
start)
  dziennik=$(mktemp "$baza/chrome-debug.XXXXXX")
  env -u DISPLAY nohup chrome-debug --port="$port" --headless=new --no-sandbox >"$dziennik" 2>&1 </dev/null &
  for _ in $(seq 1 80); do
    curl -sf "http://127.0.0.1:$port/json/version" >/dev/null && break
    sleep 0.25
  done
  if ! curl -sf "http://127.0.0.1:$port/json/version" >/dev/null; then
    echo "Chrome nie wystawił portu $port; dziennik: $dziennik" >&2
    exit 1
  fi
  rm "$dziennik"
  echo "http://127.0.0.1:$port"
  ;;
stop)
  for profil in "$baza"/lighthouse.*; do
    pid=$(cat "$profil/chrome.pid" 2>/dev/null || true)
    [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null || continue
    if [ "$(head -n 1 "$profil/DevToolsActivePort" 2>/dev/null)" != "$port" ] &&
      ! { tr '\0' ' ' <"/proc/$pid/cmdline"; } 2>/dev/null | grep -q -- "--remote-debugging-port=$port "; then
      continue
    fi
    kill "$pid" 2>/dev/null || true
    for _ in $(seq 1 40); do
      kill -0 "$pid" 2>/dev/null || break
      sleep 0.25
    done
    rm -r "$profil"
    echo "zamknięto Chrome z portem $port"
    exit 0
  done
  echo "brak Chrome z portem $port"
  ;;
*)
  echo "użycie: chrome.sh start|stop PORT" >&2
  exit 2
  ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `browser-use` · danaco-id-1064 · plik `scripts/chrome.sh`
