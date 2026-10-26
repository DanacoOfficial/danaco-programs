#!/usr/bin/env bash
# skill: ffmpeg
# danaco-id: danaco-id-1130
# program: ffmpeg
# plik: scripts/arkusz-klatek.sh
# Arkusz klatek (siatka z czasem każdej klatki) do oceny filmu wzrokiem: równomiernie rozłożone ujęcia
# całego filmu w jednym PNG. Obejrzyj wynik narzędziem Read.
# Użycie: arkusz-klatek.sh FILM WYNIK.png [KOLUMNY=4] [LICZBA_KLATEK=12] [SZEROKOSC_KLATKI=480]
set -euo pipefail
film="$1"; wynik="$2"; kolumny="${3:-4}"; liczba="${4:-12}"; szer="${5:-480}"
kroj=/danaco-nexus/danaco-programs/assets/kroje/IBMPlexMono-Bold.ttf
czas=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$film")
wiersze=$(( (liczba + kolumny - 1) / kolumny ))
odstep=$(python3 -c "print(float('$czas')/$liczba)")
ffmpeg -nostdin -v error -y -i "$film" -vf \
  "fps=1/$odstep,scale=$szer:-2,drawtext=fontfile=$kroj:text='%{pts\\:hms}':x=8:y=8:fontsize=h*0.06:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=5,tile=${kolumny}x${wiersze}:padding=6:color=0x202020" \
  -frames:v 1 -update 1 "$wynik"
echo "zapisano: $wynik"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ffmpeg` · danaco-id-1130 · plik `scripts/arkusz-klatek.sh`
