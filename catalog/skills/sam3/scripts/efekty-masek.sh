#!/usr/bin/env bash
# skill: sam3
# danaco-id: danaco-id-1167
# program: sam3
# plik: scripts/efekty-masek.sh
# Efekty na filmie z sekwencją masek sam3: ostry obiekt na rozmytym tle albo sam obiekt z kanałem alfa (WebM VP9).
# Klatkaż sekwencji masek musi równać się klatkażowi filmu, inaczej maski rozjadą się w czasie.
# Użycie: efekty-masek.sh FILM KATALOG_MASEK rozmyte-tlo|alfa WYNIK
set -euo pipefail
[ $# -eq 4 ] || { echo "użycie: efekty-masek.sh FILM KATALOG_MASEK rozmyte-tlo|alfa WYNIK" >&2; exit 2; }
film=$1; maski=$2; tryb=$3; wynik=$4
fps=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$film")
case "$tryb" in
  rozmyte-tlo)
    ffmpeg -nostdin -v error -y -i "$film" -framerate "$fps" -i "$maski/%05d.png" -filter_complex \
      '[1:v]format=gray[m];[0:v]split[a][b];[a]boxblur=8[tlo];[b][m]alphamerge[obj];[tlo][obj]overlay=format=auto,format=yuv420p' \
      -c:v libx264 -crf 20 "$wynik" ;;
  alfa)
    ffmpeg -nostdin -v error -y -i "$film" -framerate "$fps" -i "$maski/%05d.png" -filter_complex \
      '[1:v]format=gray[m];[0:v][m]alphamerge,format=yuva420p' \
      -c:v libvpx-vp9 -b:v 0 -crf 32 -auto-alt-ref 0 "$wynik" ;;
  *) echo "tryb: rozmyte-tlo albo alfa" >&2; exit 2 ;;
esac
echo "zapisano $wynik ($(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$wynik") klatek)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sam3` · danaco-id-1167 · plik `scripts/efekty-masek.sh`
