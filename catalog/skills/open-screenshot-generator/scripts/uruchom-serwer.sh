#!/usr/bin/env bash
# skill: open-screenshot-generator
# danaco-id: danaco-id-0943
# program: open-screenshot-generator
# plik: scripts/uruchom-serwer.sh
#
# Uruchamia serwer edytora w tle w osobnej sesji procesu i czeka na odpowiedź HTTP.
# Użycie: uruchom-serwer.sh [port]   (bez portu wybiera wolny port z zakresu 20000-39999)
# Wyjście: dwa wiersze do wczytania przez eval: SERWER_PORT=... i SERWER_PID=...
set -u

port_wolny() { ! (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }

port="${1:-}"
if [ -z "$port" ]; then
  for _ in $(seq 1 50); do
    kandydat=$((20000 + RANDOM % 20000))
    if port_wolny "$kandydat"; then
      port="$kandydat"
      break
    fi
  done
fi

if [ -z "$port" ] || ! port_wolny "$port"; then
  echo "port zajęty albo niedostępny: ${port:-brak}" >&2
  exit 1
fi

setsid open-screenshot-generator "$port" >/dev/null 2>&1 &
pid=$!

for _ in $(seq 1 40); do
  if curl -sS -o /dev/null -m 2 "http://127.0.0.1:$port/" 2>/dev/null; then
    echo "SERWER_PORT=$port"
    echo "SERWER_PID=$pid"
    exit 0
  fi
  sleep 0.5
done

kill -TERM -- "-$pid" 2>/dev/null
echo "serwer nie odpowiedział na porcie $port" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `open-screenshot-generator` · danaco-id-0943 · plik `scripts/uruchom-serwer.sh`
