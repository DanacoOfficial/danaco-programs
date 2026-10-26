#!/usr/bin/env bash
# skill: gltf-waliduj
# danaco-id: danaco-id-0018
# program: gltf-waliduj
# plik: scripts/kontrola-modelu.sh
#
# Kontrola jakości modelu: waliduje plik poleceniem gltf-waliduj i opiera decyzję na kodzie
# wyjścia, nie na tekście komunikatu. Wypisuje model-przyjety albo model-odrzucony.
# Użycie: bash kontrola-modelu.sh model.glb
set -eu

if [ "$#" -ne 1 ]; then
  echo "użycie: kontrola-modelu.sh model.glb" >&2
  exit 2
fi

katalog_skryptu=$(cd "$(dirname "$0")" && pwd)
raport=$(mktemp "${TMPDIR:-.}/raport-XXXXXX.json")

if gltf-waliduj "$1" --json "$raport"; then
  python3 -I "$katalog_skryptu/czytaj-raport.py" "$raport"
  echo "model-przyjety"
else
  echo "model-odrzucony"
  exit 1
fi

# Skill `gltf-waliduj` · danaco-id-0018 · plik `scripts/kontrola-modelu.sh`
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
