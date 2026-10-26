#!/bin/sh
# skill: wagtail · danaco-id: danaco-id-1116 · program: wagtail · plik: scripts/podglad.sh
# Serwer podglądu na wolnym porcie 127.0.0.1, pobranie podanych ścieżek do plików, zatrzymanie serwera.
set -eu
[ -f manage.py ] || { echo "uruchom w katalogu projektu (brak manage.py)" >&2; exit 1; }
[ "$#" -gt 0 ] || { echo "użycie: podglad.sh <ścieżka> [ścieżka…]" >&2; exit 1; }
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
python-web manage.py runserver "127.0.0.1:$port" --noreload >podglad-serwer.log 2>&1 &
serwer=$!
trap 'kill "$serwer" 2>/dev/null || true' EXIT
gotowy=0
for _ in $(seq 100); do
  if curl -s -o /dev/null "http://127.0.0.1:$port/"; then gotowy=1; break; fi
  sleep 0.3
done
[ "$gotowy" = 1 ] || { echo "serwer nie wystartował:" >&2; tail -5 podglad-serwer.log >&2; exit 1; }
nr=0
for sciezka in "$@"; do
  nr=$((nr + 1))
  kod=$(curl -s -o "podglad-$nr.html" -w '%{http_code}' "http://127.0.0.1:$port$sciezka")
  echo "$kod $sciezka -> podglad-$nr.html"
done
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
