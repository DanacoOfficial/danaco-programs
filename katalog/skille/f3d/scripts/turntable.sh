#!/usr/bin/env bash
# skill: f3d
# danaco-id: danaco-id-0014
# program: f3d
# plik: scripts/turntable.sh
#
# Użycie: turntable.sh <model> <katalog-wyjscia> [liczba-klatek] [bok-klatki]
# Zmienna HDRI wskazuje plik .hdr oświetlający scenę. Klatki k_000.png, k_001.png ... obejmują
# pełny obrót bez powtórzenia klatki 360 stopni; nazwy z zerami wiodącymi zachowują kolejność.
set -eu

model=${1:?podaj plik modelu}
katalog=${2:?podaj katalog wyjścia}
klatki=${3:-36}
bok=${4:-1000}
hdri=${HDRI:-}

mkdir -p "$katalog"

opcje=(--verbose=quiet --resolution="$bok,$bok")
if [ -n "$hdri" ]; then
  opcje+=(--hdri-file="$hdri" --hdri-ambient -t)
fi

for ((i = 0; i < klatki; i++)); do
  azymut=$((i * 360 / klatki))
  f3d "${opcje[@]}" --output="$(printf '%s/k_%03d.png' "$katalog" "$i")" \
    --camera-azimuth-angle="$azymut" "$model"
done

ffmpeg9 -y -loglevel error -framerate 24 -i "$katalog/k_%03d.png" -vf scale=500:500 \
  -c:v libx264 -pix_fmt yuv420p -crf 20 "$katalog/obrot.mp4"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `f3d` · danaco-id-0014 · plik `scripts/turntable.sh`
