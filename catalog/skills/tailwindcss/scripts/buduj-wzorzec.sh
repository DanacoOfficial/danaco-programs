#!/usr/bin/env bash
# skill: tailwindcss
# danaco-id: danaco-id-1246
# program: tailwindcss
# plik: scripts/buduj-wzorzec.sh
# Buduje CSS katalogu ze stroną (wejscie.css + index.html), kopiuje wynik do katalogu docelowego
# i wykonuje kontrolę wizualną: zrzuty w trzech szerokościach oraz pomiary.
# Użycie: buduj-wzorzec.sh KATALOG_Z_WEJSCIE_CSS KATALOG_WYNIKU [opcje zrzuty-i-pomiar.mjs]
set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "Użycie: $0 KATALOG_Z_WEJSCIE_CSS KATALOG_WYNIKU [opcje pomiaru]" >&2
  exit 2
fi
zrodlo=$(cd "$1" && pwd)
wynik=$2
shift 2
katalog_skilla=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)

mkdir -p "$wynik"
wynik=$(cd "$wynik" && pwd)
(cd "$zrodlo" && nice -n 10 timeout 120 tailwindcss -i wejscie.css -o "$wynik/style.css" --minify 2>&1 | tail -n 1)
cp "$zrodlo"/*.html "$wynik"/
nice -n 10 timeout 300 node "$katalog_skilla/scripts/zrzuty-i-pomiar.mjs" "file://$wynik/index.html" \
  --katalog "$wynik" "$@"

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tailwindcss` · danaco-id-1246 · plik `scripts/buduj-wzorzec.sh`
