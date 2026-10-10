#!/usr/bin/env bash
# skill: verthor
# danaco-id: danaco-id-1174
# program: verthor
# plik: scripts/rozmyte-tlo.sh
# Pion z całego obrazu bez kadrowania: poziomy film w środku na rozmytym, przyciemnionym tle z tego samego filmu.
# Dla slajdów, plansz i produktu na stole, gdzie przycinanie wycięłoby treść. Pasy nad i pod obrazem mieszczą tytuł i napisy.
# Użycie: rozmyte-tlo.sh WEJŚCIE.mp4 WYJŚCIE.mp4 [SZER=1080] [WYS=1920]
set -euo pipefail
[ $# -ge 2 ] && [ -f "$1" ] || { echo "użycie: rozmyte-tlo.sh WEJŚCIE WYJŚCIE [SZER] [WYS]" >&2; exit 2; }
szer=${3:-1080}; wys=${4:-1920}
(( szer % 2 == 0 && wys % 2 == 0 )) || { echo "wymiary muszą być parzyste" >&2; exit 2; }
ffmpeg -nostdin -v error -y -i "$1" -filter_complex \
  "[0]scale=$szer:$wys:force_original_aspect_ratio=increase,crop=$szer:$wys,boxblur=30:3,eq=brightness=-0.08[tlo];[0]scale=$szer:-2[fg];[tlo][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,scale=out_range=tv,format=yuv420p" \
  -c:v libx264 -crf 21 -pix_fmt yuv420p -c:a copy "$2"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$2"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `verthor` · danaco-id-1174 · plik `scripts/rozmyte-tlo.sh`
