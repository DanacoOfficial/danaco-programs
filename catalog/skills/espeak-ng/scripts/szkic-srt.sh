#!/bin/bash
# skill: espeak-ng
# danaco-id: danaco-id-0494
# program: espeak-ng
# plik: scripts/szkic-srt.sh
# Szkic napisów SRT z czasów wymowy espeak-ng: jedna niepusta linia tekstu to jedna plansza.
# Użycie: szkic-srt.sh TEKST.txt [TEMPO] > szkic.srt   (TEMPO 147 przybliża Pipera z głosem gosia)
set -euo pipefail
export LC_ALL=C
tekst=$1
tempo=${2:-160}
przerwa=0.2
tmp=$(mktemp -d "${TMPDIR:-/tmp}/szkic-srt.XXXXXX")
trap 'rm -r "$tmp"' EXIT

czas() {
  awk -v t="$1" 'BEGIN { ms = int(t * 1000 + 0.5); printf "%02d:%02d:%02d,%03d", int(ms / 3600000), int(ms / 60000) % 60, int(ms / 1000) % 60, ms % 1000 }'
}

start=0
nr=0
while IFS= read -r linia; do
  [ -z "$linia" ] && continue
  nr=$((nr + 1))
  espeak-ng -v pl -s "$tempo" -z -w "$tmp/l.wav" "$linia"
  dlugosc=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$tmp/l.wav")
  koniec=$(awk -v a="$start" -v b="$dlugosc" 'BEGIN { print a + b }')
  printf '%d\n%s --> %s\n%s\n\n' "$nr" "$(czas "$start")" "$(czas "$koniec")" "$linia"
  start=$(awk -v a="$koniec" -v p="$przerwa" 'BEGIN { print a + p }')
done < "$tekst"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `espeak-ng` · danaco-id-0494 · plik `scripts/szkic-srt.sh`
