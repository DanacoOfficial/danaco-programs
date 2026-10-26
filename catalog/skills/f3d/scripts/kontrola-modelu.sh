#!/usr/bin/env bash
# skill: f3d
# danaco-id: danaco-id-0014
# program: f3d
# plik: scripts/kontrola-modelu.sh
#
# Użycie: kontrola-modelu.sh <model>
# Wypisuje liczbę punktów i wielokątów (gdy czytnik formatu je podaje: glTF, GLB, STL, PLY), obwiednię
# i wymiary sceny. Kod wyjścia: 0 model poprawny, 1 model nie został wczytany, 2 model pusty
# (obwiednia odwrócona albo 0 punktów). Czytnik OBJ w f3d 3.2 nie podaje liczby punktów.
set -u

model=${1:?podaj plik modelu}

if ! raport=$(f3d --no-render --verbose=debug "$model" 2>&1); then
  echo "f3d nie wczytał modelu: $model" >&2
  exit 1
fi
raport=$(printf '%s\n' "$raport" | sed 's/\x1b\[[0-9;]*m//g')

printf '%s\n' "$raport" | /usr/bin/grep -E "Number of (points|polygons)|Scene bounding box" | sed 's/^ *//'

punkty=$(printf '%s\n' "$raport" | sed -n 's/.*Number of points: *\([0-9][0-9]*\).*/\1/p' | head -n 1)
obwiednia=$(printf '%s\n' "$raport" | sed -n 's/^Scene bounding box: *//p' | head -n 1)
if [ -z "$obwiednia" ]; then
  echo "f3d nie podał obwiedni sceny: $model" >&2
  exit 1
fi
wymiary=$(awk -F, '{ dx = $2 - $1; dy = $4 - $3; dz = $6 - $5
  if (dx < 0 || dy < 0 || dz < 0) { print "pusty"; exit }
  printf "%.4g x %.4g x %.4g\n", dx, dy, dz }' <<< "$obwiednia")
if [ "$wymiary" = "pusty" ] || [ "${punkty:-1}" -eq 0 ]; then
  echo "model pusty (brak geometrii): $model" >&2
  exit 2
fi
echo "Wymiary (x, y, z): $wymiary"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `f3d` · danaco-id-0014 · plik `scripts/kontrola-modelu.sh`
