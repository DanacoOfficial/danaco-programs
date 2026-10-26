#!/bin/sh
# skill: mitmproxy
# danaco-id: danaco-id-0072
# program: mitmproxy
# plik: scripts/nagraj-przeplyw.sh
# Użycie: nagraj-przeplyw.sh PORT_PROXY PORT_CELU PLIK_NAGRANIA
# Uruchamia lokalny cel HTTPS i mitmdump, wykonuje jedno żądanie przez proxy
# i zatrzymuje oba procesy. Nagranie nadaje się do przeglądu poleceniem mitmproxy -r.
set -e
proxy="$1"
cel="$2"
nagranie="$3"
skrypty="$(dirname "$0")"
K="$PWD/konf"
sh "$skrypty/przygotuj-cel.sh" "$cel"
mitmdump --set confdir="$K" --listen-host 127.0.0.1 --listen-port "$proxy" \
  --set ssl_verify_upstream_trusted_ca="$PWD/cel.crt" -w "$nagranie" > mitm.log 2>&1 &
echo $! > mitm.pid
sh "$skrypty/czekaj-na-port.sh" "$proxy"
curl -s -x "http://127.0.0.1:$proxy" --cacert "$K/mitmproxy-ca-cert.pem" \
  "https://127.0.0.1:$cel/dane.json" > odpowiedz.json
kill "$(cat mitm.pid)" "$(cat cel.pid)"
sleep 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mitmproxy` · danaco-id-0072 · plik `scripts/nagraj-przeplyw.sh`
