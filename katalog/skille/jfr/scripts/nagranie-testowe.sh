#!/bin/bash
# skill: jfr
# danaco-id: danaco-id-0746
# program: jfr
# plik: scripts/nagranie-testowe.sh
# Nagrywa w bieżącym katalogu plik nagranie.jfr: aplikacja testowa w trybie TRYB działa SEKUNDY
# z -XX:StartFlightRecording (ustawienia profile), a nagranie zapisuje się przy jej zakończeniu.
# Użycie: nagranie-testowe.sh [praca|wyciek|zakleszczenie] [SEKUNDY]
set -eu
katalog=$(cd "$(dirname "$0")" && pwd)
tryb=${1:-praca}
sekundy=${2:-4}
pid=$(bash "$katalog/jvm-testowa.sh" "$tryb" "$sekundy" \
    "-XX:StartFlightRecording=filename=$PWD/nagranie.jfr,settings=profile")
for _ in $(seq $(( (sekundy + 30) * 5 ))); do
  kill -0 "$pid" 2>/dev/null || break
  sleep 0.2
done
test -s nagranie.jfr || { echo "brak nagrania nagranie.jfr" >&2; exit 1; }
echo "$PWD/nagranie.jfr"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jfr` · danaco-id-0746 · plik `scripts/nagranie-testowe.sh`
