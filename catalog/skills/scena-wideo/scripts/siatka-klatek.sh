#!/usr/bin/env bash
# skill: scena-wideo
# danaco-id: danaco-id-1168
# program: scena-wideo
# plik: scripts/siatka-klatek.sh
# Siatka równomiernie wybranych klatek filmu w jednym PNG do oglądania narzędziem Read.
# Użycie: siatka-klatek.sh FILM SIATKA.png [LICZBA_KLATEK=5]
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: siatka-klatek.sh FILM SIATKA.png [LICZBA]" >&2; exit 2; }
film=$1; siatka=$2; n=${3:-5}
[ -f "$film" ] || { echo "brak pliku: $film" >&2; exit 2; }
total=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$film")
(( total >= 1 )) || { echo "film nie ma klatek" >&2; exit 1; }
(( n > total )) && n=$total
krok=$(( total / n )); (( krok >= 1 )) || krok=1
ffmpeg -nostdin -v error -y -i "$film" -vf "select='not(mod(n,$krok))',tile=${n}x1" -frames:v 1 -update 1 "$siatka"
[ -s "$siatka" ] || { echo "nie powstała siatka" >&2; exit 1; }
echo "klatek ${total}, w siatce ${n}, krok ${krok}"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scena-wideo` · danaco-id-1168 · plik `scripts/siatka-klatek.sh`
