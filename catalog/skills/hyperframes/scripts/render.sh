#!/usr/bin/env bash
# skill: hyperframes
# danaco-id: danaco-id-1139
# program: hyperframes
# plik: scripts/render.sh
# Renderuje projekt HyperFrames na serwerze współdzielonym: niski priorytet, 2 procesy robocze,
# limit czasu, a po renderze kontrola pliku (kod wyjścia programu nie wystarcza do oceny wyniku).
# Użycie: render.sh PROJEKT WYNIK [opcje hyperframes render, np. -q draft --format webm --variables '{...}']
set -uo pipefail
[ $# -ge 2 ] || { echo "użycie: render.sh PROJEKT WYNIK [opcje]" >&2; exit 2; }
projekt=$1; wynik=$2; shift 2
[ -f "$projekt/index.html" ] || { echo "brak pliku index.html w projekcie $projekt" >&2; exit 2; }
mkdir -p "$(dirname "$wynik")"
dziennik=$(mktemp "${TMPDIR:-/tmp}/hf-render.XXXXXX")
trap 'rm -f "$dziennik"' EXIT
OMP_NUM_THREADS=4 nice -n 10 timeout "${LIMIT_RENDERU:-1800}" \
  hyperframes render "$projekt" -o "$wynik" -w "${PROCESY_ROBOCZE:-2}" --quiet "$@" >"$dziennik" 2>&1
kod=$?
if [ $kod -ne 0 ] || [ ! -s "$wynik" ]; then
  echo "render nie powiódł się (kod $kod); ostatnie wiersze dziennika:" >&2
  grep -v 'Render:trace' "$dziennik" | tail -15 >&2
  exit 1
fi
ffprobe -v error -show_entries stream=codec_name,pix_fmt,width,height,nb_frames:format=duration -of compact "$wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hyperframes` · danaco-id-1139 · plik `scripts/render.sh`
