#!/usr/bin/env bash
# skill: opentelemetry-instrument
# danaco-id: danaco-id-0315
# program: opentelemetry-instrument
# plik: scripts/czekaj-na-gotowosc.sh
set -u

if [ "$#" -lt 1 ] || [ "$#" -gt 3 ]; then
  echo "użycie: czekaj-na-gotowosc.sh PORT [SCIEZKA] [LICZBA_PROB]" >&2
  exit 2
fi

port=$1
sciezka=${2:-/zdrowie}
proby=${3:-80}

case $port in
  '' | *[!0-9]*)
    echo "port musi być liczbą: $port" >&2
    exit 2
    ;;
esac
case $proby in
  '' | *[!0-9]*)
    echo "liczba prób musi być liczbą: $proby" >&2
    exit 2
    ;;
esac

for _ in $(seq 1 "$proby"); do
  if curl -sf "http://127.0.0.1:${port}${sciezka}" > /dev/null; then
    exit 0
  fi
  sleep 0.1
done

echo "serwer na porcie $port nie odpowiedział na $sciezka po $proby próbach" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `opentelemetry-instrument` · danaco-id-0315 · plik `scripts/czekaj-na-gotowosc.sh`
