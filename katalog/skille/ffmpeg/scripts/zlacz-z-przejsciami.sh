#!/usr/bin/env bash
# skill: ffmpeg
# danaco-id: danaco-id-1130
# program: ffmpeg
# plik: scripts/zlacz-z-przejsciami.sh
# Łączy dowolną liczbę klipów (różne rozdzielczości, kl./s, z dźwiękiem lub bez) z przejściami xfade
# i płynnym przejściem dźwięku acrossfade. Wyrównuje klipy do 1920x1080 25 kl./s, oblicza przesunięcia.
# Użycie: zlacz-z-przejsciami.sh WYNIK.mp4 PRZEJSCIE CZAS_PRZEJSCIA KLIP1 KLIP2 [KLIP3 ...]
#   PRZEJSCIE: nazwa xfade (fade, fadeblack, wipeleft, slideleft, circleopen, dissolve, smoothleft ...)
#   Zmienne: SZEROKOSC=1920 WYSOKOSC=1080 KLATKI=25 CRF=20
set -euo pipefail
wynik="$1"; przejscie="$2"; d="$3"; shift 3
[ "$#" -ge 2 ] || { echo "potrzeba co najmniej dwóch klipów" >&2; exit 2; }
sz="${SZEROKOSC:-1920}"; wy="${WYSOKOSC:-1080}"; kl="${KLATKI:-25}"; crf="${CRF:-20}"
wejscia=(); graf=""; n=0; offset=""; suma=0
for klip in "$@"; do
  wejscia+=(-i "$klip")
  dl=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$klip")
  ma_dzwiek=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$klip" | head -1)
  python3 -c "import sys; sys.exit(0 if float('$dl') > 2*float('$d') else 1)" \
    || { echo "klip $klip (${dl} s) jest za krótki na przejście $d s z obu stron" >&2; exit 2; }
  graf+="[$n:v]scale=$sz:$wy:force_original_aspect_ratio=decrease,pad=$sz:$wy:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=$kl,format=yuv420p[v$n];"
  if [ -n "$ma_dzwiek" ]; then
    graf+="[$n:a]aresample=48000,aformat=channel_layouts=stereo[a$n];"
  else
    graf+="anullsrc=r=48000:cl=stereo,atrim=0:$dl[a$n];"
  fi
  suma=$(python3 -c "print(round($suma + float('$dl'), 3))")
  n=$((n + 1))
done
poprz_v="v0"; poprz_a="a0"; suma=0
for ((i = 1; i < n; i++)); do
  dl_poprz=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "${!i}")
  suma=$(python3 -c "print(round($suma + float('$dl_poprz') - float('$d'), 3))")
  graf+="[$poprz_v][v$i]xfade=transition=$przejscie:duration=$d:offset=$suma[xv$i];"
  graf+="[$poprz_a][a$i]acrossfade=d=$d[xa$i];"
  poprz_v="xv$i"; poprz_a="xa$i"
done
graf="${graf%;}"
ffmpeg -nostdin -v error -y "${wejscia[@]}" -filter_complex "$graf" -map "[$poprz_v]" -map "[$poprz_a]" \
  -c:v libx264 -preset medium -crf "$crf" -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$wynik"
echo "zapisano: $wynik ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$wynik") s)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ffmpeg` · danaco-id-1130 · plik `scripts/zlacz-z-przejsciami.sh`
