#!/bin/sh
# skill: audiocpp-audiocpp-server
# danaco-id: danaco-id-0486
# program: audiocpp-audiocpp_server
# plik: scripts/serwer-probny.sh
#
# Uruchamia serwer audio.cpp z interfejsem WWW na adresie lokalnym, wypisuje odpowiedź /health i kod
# HTTP strony głównej, a następnie zatrzymuje serwer. Kod wyjścia 1, gdy serwer nie odpowiedział.
# Użycie: serwer-probny.sh [PORT]

port="${1:-28090}"
dziennik="${TMPDIR:-/danaco-nexus/danaco-cache}/serwer-audiocpp-$port.log"
liczba_prob=20

audiocpp-audiocpp_server --host 127.0.0.1 --port "$port" --backend cpu --ui > "$dziennik" 2>&1 &
pid=$!

zdrowie=""
proba=0
while [ "$proba" -lt "$liczba_prob" ]; do
  zdrowie=$(curl -s "http://127.0.0.1:$port/health")
  [ -n "$zdrowie" ] && break
  proba=$((proba + 1))
  sleep 1
done

if [ -z "$zdrowie" ]; then
  echo "serwer nie odpowiedział, dziennik: $dziennik" >&2
  kill "$pid" 2>/dev/null
  exit 1
fi

kod=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$port/")
echo "health=$zdrowie"
echo "interfejs=$kod"
kill "$pid" 2>/dev/null
wait "$pid" 2>/dev/null

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `audiocpp-audiocpp-server` · danaco-id-0486 · plik `scripts/serwer-probny.sh`
