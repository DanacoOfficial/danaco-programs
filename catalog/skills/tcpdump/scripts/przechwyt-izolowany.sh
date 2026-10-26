#!/usr/bin/env bash
# skill: tcpdump
# danaco-id: danaco-id-1203
# program: tcpdump
# plik: scripts/przechwyt-izolowany.sh
# Przechwyt bez sudo w izolowanej przestrzeni nazw sieci (unshare -rn): widać tylko ruch polecenia uruchomionego w środku na lo.
# Użycie: przechwyt-izolowany.sh PLIK.pcap 'FILTR' POLECENIE [ARGUMENTY...] ; kod wyjścia jak tcpdump albo 2 przy błędnym wywołaniu
set -euo pipefail

if [ "${1:-}" != "--w-przestrzeni" ]; then
  if [ "$#" -lt 3 ]; then
    echo "użycie: przechwyt-izolowany.sh PLIK.pcap 'FILTR' POLECENIE [ARGUMENTY...]" >&2
    exit 2
  fi
  exec unshare -rn bash "$0" --w-przestrzeni "$@"
fi

shift
plik="$1"
filtr="$2"
shift 2

ip link set lo up
tcpdump -nn -i lo -Z root --immediate-mode -U -w "$plik" "$filtr" 2> tcpdump-stderr.txt &
pid_tcpdump=$!
for _ in $(seq 1 50); do
  grep -q 'listening on' tcpdump-stderr.txt 2>/dev/null && break
  sleep 0.1
done

"$@" > polecenie-wyjscie.txt 2>&1 || echo "polecenie zakończone kodem $?" >&2
sleep 0.3
kill -INT "$pid_tcpdump"
wait "$pid_tcpdump" || true
grep -E 'packets (captured|received)' tcpdump-stderr.txt || cat tcpdump-stderr.txt >&2
rm tcpdump-stderr.txt polecenie-wyjscie.txt

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tcpdump` · danaco-id-1203 · plik `scripts/przechwyt-izolowany.sh`
