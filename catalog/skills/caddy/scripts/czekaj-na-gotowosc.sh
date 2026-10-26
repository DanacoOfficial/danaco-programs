#!/usr/bin/env bash
# skill: caddy
# danaco-id: danaco-id-0254
# program: caddy
# plik: scripts/czekaj-na-gotowosc.sh
#
# Czeka, aż serwer na 127.0.0.1 odpowie na wskazanej ścieżce.
# Użycie: czekaj-na-gotowosc.sh PORT [SCIEZKA] [LICZBA_PROB]
# Domyślnie ścieżka to /, a liczba prób 80 (co 0,1 s).
set -u

if [ "$#" -lt 1 ] || [ "$#" -gt 3 ]; then
  echo "użycie: czekaj-na-gotowosc.sh PORT [SCIEZKA] [LICZBA_PROB]" >&2
  exit 2
fi

port=$1
sciezka=${2:-/}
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
  if curl -s -o /dev/null "http://127.0.0.1:${port}${sciezka}"; then
    exit 0
  fi
  sleep 0.1
done

echo "serwer na porcie $port nie odpowiedział na $sciezka po $proby próbach" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `caddy` · danaco-id-0254 · plik `scripts/czekaj-na-gotowosc.sh`
