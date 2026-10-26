#!/bin/bash
# skill: align-image-stack
# danaco-id: danaco-id-0946
# program: align_image_stack
# plik: scripts/rozbieznosc.sh
# Rozbieżność krawędzi dwóch klatek: 1 - znormalizowana korelacja map krawędzi (0 = krawędzie się pokrywają).
# Jasność jest wyrównywana (-auto-level), więc działa także dla klatek o różnej ekspozycji.
#   rozbieznosc.sh KLATKA_A KLATKA_B
set -euo pipefail
export LC_ALL=C
tmp=$(mktemp -d)
trap 'rm -r "$tmp"' EXIT
for i in 1 2; do
  plik=${!i}
  magick "$plik" -alpha off +repage -colorspace Gray -auto-level -edge 1 -blur 0x1 "$tmp/k$i.png"
done
wynik=$(magick compare -metric NCC "$tmp/k1.png" "$tmp/k2.png" null: 2>&1 || true)
echo "$wynik" | awk -v a="$1" -v b="$2" '{gsub(/[()]/, "", $2); printf "rozbieznosc %s %s: %.3f\n", a, b, $2}'
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `align-image-stack` · danaco-id-0946 · plik `scripts/rozbieznosc.sh`
