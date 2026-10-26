#!/usr/bin/env bash
# skill: ffmpeg
# danaco-id: danaco-id-1130
# program: ffmpeg
# plik: scripts/format-spolecznosciowy.sh
# Wersja filmu pod media społecznościowe z oryginału: 9x16 (1080x1920), 1x1 (1080x1080), 4x5 (1080x1350).
# Tryb "tlo" (domyślny) zachowuje cały kadr na rozmytym tle, tryb "kadr" przycina do środka
# (albo do punktu x:y z zmiennej SRODEK_X, część szerokości 0-1).
# Użycie: format-spolecznosciowy.sh WEJSCIE WYNIK.mp4 9x16|1x1|4x5 [tlo|kadr]
set -euo pipefail
we="$1"; wy="$2"; format="$3"; tryb="${4:-tlo}"
case "$format" in
  9x16) w=1080; h=1920 ;;
  1x1)  w=1080; h=1080 ;;
  4x5)  w=1080; h=1350 ;;
  *) echo "format: 9x16, 1x1 albo 4x5" >&2; exit 2 ;;
esac
sx="${SRODEK_X:-0.5}"
if [ "$tryb" = "kadr" ]; then
  graf="[0:v]crop='min(iw,ih*$w/$h)':'min(ih,iw*$h/$w)':'max(0,min(iw-ow,iw*$sx-ow/2))':'(ih-oh)/2',scale=$w:$h,setsar=1,format=yuv420p[v]"
else
  graf="[0:v]split[a][b];[a]scale=$w:$h:force_original_aspect_ratio=increase,crop=$w:$h,gblur=sigma=30,eq=brightness=-0.08[tlo];[b]scale=$w:$h:force_original_aspect_ratio=decrease[pierwszy];[tlo][pierwszy]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p[v]"
fi
ffmpeg -nostdin -v error -y -i "$we" -filter_complex "$graf" -map "[v]" -map "0:a?" \
  -c:v libx264 -preset medium -crf 21 -profile:v high -g 50 -c:a aac -b:a 160k -ar 48000 -movflags +faststart "$wy"
echo "zapisano: $wy"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ffmpeg` · danaco-id-1130 · plik `scripts/format-spolecznosciowy.sh`
