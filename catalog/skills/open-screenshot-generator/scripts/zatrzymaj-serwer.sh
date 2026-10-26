#!/usr/bin/env bash
# skill: open-screenshot-generator
# danaco-id: danaco-id-0943
# program: open-screenshot-generator
# plik: scripts/zatrzymaj-serwer.sh
#
# Zatrzymuje serwer edytora uruchomiony przez uruchom-serwer.sh i potwierdza zwolnienie portu.
# Użycie: zatrzymaj-serwer.sh <pid> <port>
# Wyjście: wiersz port-zwolniony (kod 0) albo komunikat o zajętym porcie (kod 1).
set -u

pid="${1:?brak numeru procesu}"
port="${2:?brak numeru portu}"

port_odpowiada() { curl -sS -m 2 -o /dev/null "http://127.0.0.1:$port/" 2>/dev/null; }

kill -TERM -- "-$pid" 2>/dev/null || kill -TERM "$pid" 2>/dev/null

for _ in $(seq 1 20); do
  if ! port_odpowiada; then
    echo "port-zwolniony"
    exit 0
  fi
  sleep 0.5
done

for slucha in $(ss -ltnpH "sport = :$port" 2>/dev/null | grep -o 'pid=[0-9]*' | cut -d= -f2 | sort -u); do
  kill -TERM "$slucha" 2>/dev/null
done
sleep 1

if port_odpowiada; then
  echo "port $port nadal zajęty" >&2
  exit 1
fi
echo "port-zwolniony"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `open-screenshot-generator` · danaco-id-0943 · plik `scripts/zatrzymaj-serwer.sh`
