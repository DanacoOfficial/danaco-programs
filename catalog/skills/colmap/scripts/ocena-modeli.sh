#!/usr/bin/env bash
# skill: colmap
# danaco-id: danaco-id-0012
# program: colmap
# plik: scripts/ocena-modeli.sh
#
# Drukuje statystyki model_analyzer dla każdego modelu w katalogu wyników mappera.
# Użycie: ocena-modeli.sh KATALOG_SPARSE
# KATALOG_SPARSE zawiera podkatalogi modeli 0, 1, ...; kod wyjścia 1, gdy nie ma żadnego modelu.
set -euo pipefail

if [ "$#" -ne 1 ] || [ ! -d "$1" ]; then
  echo "użycie: $0 KATALOG_SPARSE" >&2
  exit 2
fi

znaleziono=0
for model in "$1"/*/; do
  [ -d "$model" ] || continue
  znaleziono=1
  echo "== model: ${model%/}"
  colmap model_analyzer --path "${model%/}" 2>&1
done

if [ "$znaleziono" -eq 0 ]; then
  echo "brak modeli w $1" >&2
  exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `colmap` · danaco-id-0012 · plik `scripts/ocena-modeli.sh`
