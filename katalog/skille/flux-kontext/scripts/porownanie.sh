#!/usr/bin/env bash
# skill: flux-kontext
# danaco-id: danaco-id-0035
# program: flux-kontext
# plik: scripts/porownanie.sh
set -uo pipefail
# Użycie: porownanie.sh ORYGINAL.png WYNIK.png [ZESTAWIENIE.png]
A=${1:?oryginal}; B=${2:?wynik}; Z=${3:-zestawienie.png}
read -r W H < <(magick identify -format '%w %h\n' "$B" | head -n 1)
magick "$A" -resize "${W}x${H}!" _oryginal.png
magick _oryginal.png "$B" +append "$Z"
ZMIENIONE=$(magick compare -metric AE -fuzz 10% _oryginal.png "$B" null: 2>&1 | cut -d' ' -f1)
WSZYSTKIE=$((W * H))
echo "zestawienie: $Z"
awk -v z="$ZMIENIONE" -v w="$WSZYSTKIE" 'BEGIN { printf "zmienione piksele: %.1f%%\n", 100 * z / w }'
rm -f _oryginal.png

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flux-kontext` · danaco-id-0035 · plik `scripts/porownanie.sh`
