#!/usr/bin/env bash
# skill: f3d
# danaco-id: danaco-id-0014
# program: f3d
# plik: scripts/miniatura.sh
#
# Użycie: miniatura.sh <model> <wynik.png> [bok-w-pikselach]
# Zmienna HDRI wskazuje plik .hdr oświetlający scenę. Render powstaje w podwójnej rozdzielczości
# i jest pomniejszany, bo daje ostrzejszy obraz niż FXAA czy SSAA w tym samym czasie.
set -eu

model=${1:?podaj plik modelu}
wynik=${2:?podaj plik wynikowy}
bok=${3:-1000}
hdri=${HDRI:-}

duzy=$(mktemp "${TMPDIR:-/tmp}/f3d-duzy-XXXXXX.png")
trap 'rm -f "$duzy"' EXIT

opcje=(--verbose=quiet --output="$duzy" --resolution="$((bok * 2)),$((bok * 2))"
  --background-color=#FFFFFF --camera-azimuth-angle=35 --camera-elevation-angle=20)
if [ -n "$hdri" ]; then
  opcje+=(--hdri-file="$hdri" --hdri-ambient -t)
fi

f3d "${opcje[@]}" "$model"
magick "$duzy" -resize "${bok}x${bok}" -strip "$wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `f3d` · danaco-id-0014 · plik `scripts/miniatura.sh`
