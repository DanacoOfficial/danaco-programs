#!/usr/bin/env bash
# skill: f3d
# danaco-id: danaco-id-0014
# program: f3d
# plik: scripts/kontrola-modelu.sh
#
# Użycie: kontrola-modelu.sh <model>
# Wypisuje liczbę punktów, wielokątów i obwiednię sceny. Kod wyjścia: 0 model poprawny,
# 1 model nie został wczytany, 2 model nie ma punktów (pusty eksport).
set -u

model=${1:?podaj plik modelu}

if ! raport=$(f3d --output=/dev/null --resolution=10,10 --verbose=debug "$model" 2>&1); then
  echo "f3d nie wczytał modelu: $model" >&2
  exit 1
fi

printf '%s\n' "$raport" | /usr/bin/grep -E "Number of (points|polygons)|bounding box"

punkty=$(printf '%s\n' "$raport" | sed -n 's/.*Number of points: *\([0-9][0-9]*\).*/\1/p' | head -n 1)
if [ "${punkty:-0}" -le 0 ]; then
  echo "model nie ma punktów: $model" >&2
  exit 2
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `f3d` · danaco-id-0014 · plik `scripts/kontrola-modelu.sh`
