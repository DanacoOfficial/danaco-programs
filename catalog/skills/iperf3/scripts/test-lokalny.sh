#!/usr/bin/env bash
# skill: iperf3
# danaco-id: danaco-id-1219
# program: iperf3
# plik: scripts/test-lokalny.sh
# Test iperf3 bez roota w izolowanej przestrzeni nazw: serwer jednorazowy -s -1 i klient na 127.0.0.1, opcjonalnie z ograniczeniem pasma netem.
# Użycie: test-lokalny.sh PLIK.json [PASMO, np. 100mbit] [OPCJE KLIENTA...] ; kod jak klient iperf3
set -euo pipefail

if [ "${1:-}" != "--w-przestrzeni" ]; then
  if [ "$#" -lt 1 ]; then
    echo "użycie: test-lokalny.sh PLIK.json [PASMO] [OPCJE KLIENTA...]" >&2
    exit 2
  fi
  exec unshare -rn bash "$0" --w-przestrzeni "$@"
fi

shift
wynik="$1"
pasmo="${2:-}"
shift
[ "$#" -gt 0 ] && shift

ip link set lo up
if [ -n "$pasmo" ] && [ "$pasmo" != "bez" ]; then
  tc qdisc add dev lo root netem rate "$pasmo"
fi

port=5201
iperf3 -s -1 -p "$port" -B 127.0.0.1 > serwer.txt 2>&1 &
pid_serwera=$!
for _ in $(seq 1 30); do
  grep -q 'Server listening' serwer.txt 2>/dev/null && break
  sleep 0.1
done

kod=0
iperf3 -c 127.0.0.1 -p "$port" -t 2 -J "$@" > "$wynik" || kod=$?
wait "$pid_serwera" || true
rm serwer.txt
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `iperf3` · danaco-id-1219 · plik `scripts/test-lokalny.sh`
