#!/bin/bash
# skill: csvw2markdown · danaco-id: danaco-id-0121 · program: csvw2markdown · plik: scripts/slownik-danych.sh
# Tworzy słownik danych w Markdown z metadanych CSVW także wtedy, gdy tabelom brakuje sekcji dialect (dopisuje ją tymczasowo).
set -euo pipefail
if [ "$#" -ne 1 ]; then
  echo "użycie: slownik-danych.sh METADANE.json > SLOWNIK.md" >&2
  exit 64
fi
katalog=$(dirname "$1")
nazwa=$(basename "$1")
tymczasowy="$katalog/.slownik-$$.json"
trap 'rm -f "$tymczasowy"' EXIT
jq '.tables[] |= (.dialect //= {"delimiter": ",", "header": true})' "$1" > "$tymczasowy"
csvw2markdown "$tymczasowy" | sed "s|$(basename "$tymczasowy")|$nazwa|g"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csvw2markdown` · danaco-id-0121 · plik `scripts/slownik-danych.sh`
