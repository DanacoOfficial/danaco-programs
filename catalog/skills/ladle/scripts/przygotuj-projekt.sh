#!/usr/bin/env bash
# skill: ladle
# danaco-id: danaco-id-1088
# program: ladle
# plik: scripts/przygotuj-projekt.sh
# Przygotowuje katalog projektu do pracy z ladle na środowisku serwera.
# Użycie: przygotuj-projekt.sh <katalog-projektu>
# node_modules jest zwykłym katalogiem z dowiązaniami do wspólnych pakietów, bo
# dev-serwer zapisuje pamięć podręczną w node_modules/.vite, a wspólny katalog jest tylko do odczytu.
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Użycie: przygotuj-projekt.sh <katalog-projektu>" >&2
  exit 2
fi

wspolne=/danaco-nexus/danaco-programs/web/prototypy-ui/program/node_modules
projekt=$1
mkdir -p "$projekt/src" "$projekt/.ladle" "$projekt/node_modules"

if [ ! -f "$projekt/package.json" ]; then
  printf '{"name":"katalog-komponentow","private":true,"type":"module"}\n' > "$projekt/package.json"
fi

for wpis in "$wspolne"/* "$wspolne"/.bin; do
  cel="$projekt/node_modules/$(basename "$wpis")"
  [ -e "$cel" ] || ln -s "$wpis" "$cel"
done

echo "gotowe: $(find "$projekt/node_modules" -maxdepth 1 -type l | wc -l) dowiązań w $projekt/node_modules"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ladle` · danaco-id-1088 · plik `scripts/przygotuj-projekt.sh`
