#!/usr/bin/env bash
# skill: inkscape · danaco-id: danaco-id-0572 · program: inkscape · plik: scripts/wektoryzuj.sh
# Raster (skan/zdjęcie logo, PNG/JPG) → SVG ścieżkami przez potrace + kontrola wierności.
# Użycie: wektoryzuj.sh WEJ.png WYJ.svg [PROG_%=50] [KOLOR=#000000] [TURDSIZE=4]
#   PROG_%   – próg jasności binaryzacji (wyżej = grubsze kształty),
#   TURDSIZE – plamki mniejsze niż N px² są usuwane (szum skanu).
# Tylko JEDNOKOLOROWE kształty; logo wielobarwne – osobno każda barwa (maska koloru → ten skrypt).
set -uo pipefail
IN=${1:?wejście}; OUT=${2:?wyjście.svg}; PR=${3:-50}; KOL=${4:-#000000}; TS=${5:-4}
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/wekt.XXXX")
# 1) do skali szarości na białym tle, powiększenie małych wejść (potrace lubi ≥ 1000 px)
w=$(magick identify -format '%w' "$IN"); sk=100; [ "$w" -lt 1000 ] && sk=$(( (1000*100 + w - 1)/w ))
magick "$IN" -background white -alpha remove -colorspace Gray -resize "${sk}%" -threshold "${PR}%" "$T/b.pbm"
# 2) potrace: -s SVG, -t turdsize, -a 1 (gładkość narożników), -O 0.2 (optymalizacja krzywych)
potrace "$T/b.pbm" -s -t "$TS" -a 1 -O 0.2 -C "$KOL" -o "$OUT"
# 3) wierność: render SVG w rozmiarze bitmapy i porównanie z binaryzacją
read -r W H < <(magick identify -format '%w %h' "$T/b.pbm")
resvg -w "$W" -h "$H" --background white "$OUT" "$T/r.png" 2>/dev/null
magick "$T/r.png" -colorspace Gray -threshold 50% "$T/r.pbm"
ae=$(magick compare -metric AE "$T/b.pbm" "$T/r.pbm" null: 2>&1 | cut -d' ' -f1)
proc=$(awk -v a="$ae" -v w="$W" -v h="$H" 'BEGIN{printf "%.3f", a*100/(w*h)}')

echo "SVG: $(stat -c %s "$OUT") B, ścieżek: $(/usr/bin/grep -c '<path' "$OUT")"
echo "Różnica pikseli vs bitmapa: ${proc}% (dobrze < 0,5%; > 1% – zmień próg lub turdsize)"
rm -r "$T" >/dev/null 2>&1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
