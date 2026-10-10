#!/usr/bin/env bash
# skill: verthor
# danaco-id: danaco-id-1174
# program: verthor
# plik: scripts/kontrola-rolki.sh
# Kontrola techniczna rolki: kodek, wymiary i proporcje, format pikseli, dźwięk, zamrożone fragmenty obrazu.
# Użycie: kontrola-rolki.sh ROLKA.mp4 [PROPORCJE=9:16]    Kod 0: zgodna; 1: niezgodna.
set -euo pipefail
[ $# -ge 1 ] && [ -f "$1" ] || { echo "użycie: kontrola-rolki.sh ROLKA.mp4 [9:16]" >&2; exit 2; }
film=$1; proporcje=${2:-9:16}
IFS=, read -r kodek szer wys piksele < <(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,pix_fmt -of csv=p=0 "$film")
audio=$(ffprobe -v error -select_streams a -show_entries stream=codec_name -of csv=p=0 "$film" | head -1)
czas=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$film")
zamrozenia=$(ffmpeg -nostdin -i "$film" -vf "freezedetect=n=0.003:d=1" -an -f null - 2>&1 | grep -c freeze_start || true)
echo "kodek $kodek ${szer}x${wys} piksele $piksele audio ${audio:-brak} czas ${czas%.*}s zamrozenia $zamrozenia"
IFS=: read -r pa pb <<<"$proporcje"
zgodne=1
(( szer * pb == wys * pa )) || { echo "proporcje ${szer}:${wys} różne od $proporcje"; zgodne=0; }
[ "$kodek" = h264 ] || [ "$kodek" = hevc ] || { echo "kodek $kodek poza h264 i hevc"; zgodne=0; }
[ "$piksele" = yuv420p ] || { echo "format pikseli $piksele zamiast yuv420p"; zgodne=0; }
(( zamrozenia == 0 )) || { echo "obraz zamarza w $zamrozenia miejscach"; zgodne=0; }
(( zgodne )) && echo rolka-ok || { echo rolka-niezgodna; exit 1; }

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `verthor` · danaco-id-1174 · plik `scripts/kontrola-rolki.sh`
