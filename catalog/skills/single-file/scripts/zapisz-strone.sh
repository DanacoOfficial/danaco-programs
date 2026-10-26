#!/usr/bin/env bash
# skill: single-file
# danaco-id: danaco-id-1104
# program: single-file
# plik: scripts/zapisz-strone.sh
# Zapisuje stronę do jednego pliku HTML i kończy się błędem, gdy serwer odpowiedział statusem 400 lub wyższym (SingleFile sam zapisuje stronę błędu z kodem 0).
# Użycie: zapisz-strone.sh URL PLIK.html [dodatkowe opcje single-file]
# Wypisuje jedno zdanie z kodem HTTP, rozmiarem i liczbą osadzonych zasobów. Chrome pracuje bez ekranu (env -u DISPLAY).
set -euo pipefail
url=${1:?podaj adres strony}
plik=${2:?podaj nazwę pliku wynikowego}
shift 2
json=$(env -u DISPLAY nice -n 10 timeout 180 single-file "$url" "$plik" --dump-json "$@")
status=$(printf '%s' "$json" | jq -r '.response.status')
if [ "$status" -ge 400 ]; then
  echo "serwer odpowiedział statusem $status dla $url; zapisana strona błędu w $plik" >&2
  exit 1
fi
osadzone=$(grep -o 'data:[a-z]*/[a-z0-9.+-]*;base64' "$plik" | wc -l)
echo "zapisano $plik: status $status, $(stat -c %s "$plik") B, osadzonych zasobów base64: $osadzone"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `single-file` · danaco-id-1104 · plik `scripts/zapisz-strone.sh`
