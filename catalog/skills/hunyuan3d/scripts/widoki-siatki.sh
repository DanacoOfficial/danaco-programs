#!/bin/bash
# skill: hunyuan3d
# danaco-id: danaco-id-1272
# program: hunyuan3d
# plik: scripts/widoki-siatki.sh
# Plansza czterech widoków siatki (przód, bok, tył, góra) do oglądania: widoki-siatki.sh SIATKA.glb PLANSZA.png [ROZDZIELCZOSC=500]
set -euo pipefail
siatka=${1:?podaj siatkę}
plansza=${2:?podaj plik planszy}
rozmiar=${3:-500}
katalog=$(mktemp -d "${TMPDIR:-/tmp}/widoki-XXXXXX")
trap 'rm -r "$katalog"' EXIT
i=0
for kat in "30 20" "120 20" "210 20" "30 80"; do
  set -- $kat
  f3d --verbose=quiet --output="$katalog/w$i.png" --resolution="$rozmiar,$rozmiar" \
    --camera-azimuth-angle="$1" --camera-elevation-angle="$2" "$siatka"
  i=$((i + 1))
done
ffmpeg -nostdin -v error -y -i "$katalog/w0.png" -i "$katalog/w1.png" -i "$katalog/w2.png" -i "$katalog/w3.png" \
  -filter_complex "[0][1]hstack=2[a];[2][3]hstack=2[b];[a][b]vstack=2" "$plansza"
echo "plansza: $plansza"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hunyuan3d` · danaco-id-1272 · plik `scripts/widoki-siatki.sh`
