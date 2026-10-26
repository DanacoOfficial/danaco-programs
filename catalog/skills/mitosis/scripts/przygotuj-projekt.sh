#!/usr/bin/env bash
# skill: mitosis
# danaco-id: danaco-id-1092
# program: mitosis
# plik: scripts/przygotuj-projekt.sh
# Przygotowuje katalog projektu do pracy z mitosis na środowisku serwera.
# Użycie: przygotuj-projekt.sh <katalog-projektu>
# node_modules jest dowiązaniem do wspólnych pakietów (mitosis zapisuje tylko w katalogu output).
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Użycie: przygotuj-projekt.sh <katalog-projektu>" >&2
  exit 2
fi

wspolne=/danaco-nexus/danaco-programs/web/prototypy-ui/program/node_modules
projekt=$1
mkdir -p "$projekt/src"

if [ ! -f "$projekt/package.json" ]; then
  printf '{"name":"biblioteka-komponentow","private":true}\n' > "$projekt/package.json"
fi

ln -sfn "$wspolne" "$projekt/node_modules"
echo "gotowe: $projekt (node_modules -> pakiety wspólne)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mitosis` · danaco-id-1092 · plik `scripts/przygotuj-projekt.sh`
