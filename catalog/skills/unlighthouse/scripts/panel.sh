#!/bin/bash
# skill: unlighthouse
# danaco-id: danaco-id-1057
# program: unlighthouse
# plik: scripts/panel.sh
# Panel unlighthouse w tle na wolnym porcie: start czeka na koniec skanu i wypisuje adres, stop zamyka panel i Chrome.
# Użycie: panel.sh start KATALOG <opcje unlighthouse>   adres panelu na wyjściu, log w KATALOG/panel.log
#         panel.sh stop KATALOG
# Port 5678 z ustawień domyślnych bywa zajęty, dlatego port i open: false idą z pliku konfiguracji.
set -uo pipefail
tryb=${1:?start albo stop}
kat=$(realpath -m "${2:?katalog panelu}")
shift 2
case "$tryb" in
start)
  mkdir -p "$kat"
  port=$(( 20000 + RANDOM % 20000 ))
  printf 'export default { server: { port: %s, open: false } }\n' "$port" >"$kat/unlighthouse.config.mjs"
  # Krótka ścieżka profilu: gniazdo SingletonSocket Chrome nie może przekroczyć 107 znaków.
  prof=$(mktemp -d "/danaco-nexus/danaco-cache/accounts/$(id -un)/tmp/ulp-XXXXXX")
  echo "$prof" >"$kat/profil"
  TMPDIR="$prof" setsid nohup unlighthouse --config-file "$kat/unlighthouse.config.mjs" "$@" >"$kat/panel.log" 2>&1 &
  echo $! >"$kat/panel.pid"
  for _ in $(seq 300); do
    if grep -q 'finished scanning' "$kat/panel.log"; then echo "http://127.0.0.1:$port/"; exit 0; fi
    kill -0 "$(cat "$kat/panel.pid")" 2>/dev/null || break
    sleep 1
  done
  cat "$kat/panel.log" >&2
  exit 1
  ;;
stop)
  kill "$(cat "$kat/panel.pid")" 2>/dev/null
  prof=$(cat "$kat/profil")
  pkill -f -- "--user-data-dir=$prof/" 2>/dev/null
  sleep 1
  pkill -9 -f -- "--user-data-dir=$prof/" 2>/dev/null
  rm -rf "$prof"
  exit 0
  ;;
*) echo "nieznany tryb: $tryb" >&2; exit 2 ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `unlighthouse` · danaco-id-1057 · plik `scripts/panel.sh`
