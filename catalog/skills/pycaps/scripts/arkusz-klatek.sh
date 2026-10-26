#!/usr/bin/env bash
# skill: pycaps
# danaco-id: danaco-id-1153
# program: pycaps
# plik: scripts/arkusz-klatek.sh
# Arkusz kontrolny z N równo rozmieszczonych klatek filmu z napisami (do obejrzenia narzędziem Read):
# czy napis mieści się w kadrze, nie zasłania twarzy ani logo i ma polskie znaki.
# Użycie: arkusz-klatek.sh FILM ARKUSZ.png [N=4] [SZEROKOSC=360]
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: arkusz-klatek.sh FILM ARKUSZ.png [N] [SZEROKOSC]" >&2; exit 2; }
film=$1; arkusz=$2; n=${3:-4}; szer=${4:-360}
dlugosc=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$film")
fps=$(python3 -c "print($n / $dlugosc)")
ffmpeg -nostdin -v error -y -i "$film" -vf "fps=$fps,scale=$szer:-1,tile=${n}x1" -frames:v 1 -update 1 "$arkusz"
echo "arkusz: $arkusz ($n klatek co $(python3 -c "print(round($dlugosc / $n, 2))") s)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pycaps` · danaco-id-1153 · plik `scripts/arkusz-klatek.sh`
