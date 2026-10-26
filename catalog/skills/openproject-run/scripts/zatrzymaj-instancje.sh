#!/usr/bin/env bash
# skill: openproject-run
# danaco-id: danaco-id-1095
# program: openproject-run
# plik: scripts/zatrzymaj-instancje.sh
# Zatrzymuje próbną instancję OpenProject utworzoną przez postaw-instancje.sh: serwer Puma i klaster PostgreSQL.
# Użycie: zatrzymaj-instancje.sh KATALOG   (katalogu nie usuwa; usunięcie kopii 1,3 GB zostaje decyzją użytkownika)
set -uo pipefail

kat=$(realpath -m "${1:?podaj katalog instancji}")
if [ -s "$kat/puma.pid" ]; then
  kill "$(cat "$kat/puma.pid")" 2> /dev/null || true
  for _ in $(seq 1 20); do
    kill -0 "$(cat "$kat/puma.pid")" 2> /dev/null || break
    sleep 1
  done
fi
if [ -d "$kat/pg" ]; then
  pg_ctl -D "$kat/pg" -m fast stop > /dev/null 2>&1 || true
fi
echo "instancja w $kat zatrzymana"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `openproject-run` · danaco-id-1095 · plik `scripts/zatrzymaj-instancje.sh`
