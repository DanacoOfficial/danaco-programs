#!/usr/bin/env bash
# skill: verthor
# danaco-id: danaco-id-1174
# program: verthor
# plik: scripts/film-testowy.sh
# Tworzy poziomy film próbny z dźwiękiem: panorama po zdjęciu grupowym (osoby do śledzenia) albo po wskazanym obrazie.
# Użycie: film-testowy.sh WYNIK.mp4 [SEKUNDY=3] [SZEROKOŚĆ=640] [OBRAZ]
set -euo pipefail
[ $# -ge 1 ] || { echo "użycie: film-testowy.sh WYNIK.mp4 [SEKUNDY] [SZER] [OBRAZ]" >&2; exit 2; }
wynik=$1; sek=${2:-3}; szer=${3:-640}
obraz=${4:-/danaco-nexus/danaco-programs/wideo/awatary/latentsync/srodowisko/insightface/data/images/t1.jpg}
[ -f "$obraz" ] || { echo "brak obrazu: $obraz" >&2; exit 2; }
wys=$(( szer * 9 / 16 / 2 * 2 ))
ffmpeg -nostdin -v error -y -loop 1 -i "$obraz" -f lavfi -i "sine=frequency=300:duration=$sek" -filter_complex \
  "[0]scale=$((szer * 2)):-2,crop=$szer:$wys:'(in_w-$szer)*t/$sek':(in_h-$wys)/2,fps=25,format=yuv420p[v]" \
  -map "[v]" -map 1:a -t "$sek" -c:v libx264 -crf 24 -c:a aac "$wynik"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `verthor` · danaco-id-1174 · plik `scripts/film-testowy.sh`
