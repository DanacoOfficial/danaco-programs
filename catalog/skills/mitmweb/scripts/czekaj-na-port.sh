#!/bin/sh
# skill: mitmweb
# danaco-id: danaco-id-0073
# program: mitmweb
# plik: scripts/czekaj-na-port.sh
port="$1"
for i in $(seq 1 40); do
  if ss -ltn | grep -q ":$port "; then
    exit 0
  fi
  sleep 0.5
done
echo "port $port nie został otwarty" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mitmweb` · danaco-id-0073 · plik `scripts/czekaj-na-port.sh`
