#!/usr/bin/env bash
# skill: acestep-mp3-codec
# danaco-id: danaco-id-0479
# program: acestep-mp3-codec
# plik: scripts/parametry-audio.sh
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "użycie: parametry-audio.sh PLIK_AUDIO" >&2
  exit 2
fi

plik="$1"

if [ ! -f "$plik" ]; then
  echo "brak pliku: $plik" >&2
  exit 1
fi

parametry="$(ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,bits_per_sample -of default=noprint_wrappers=1 "$plik")"
czas="$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 "$plik")"
rozmiar="$(wc -c < "$plik" | tr -d '[:space:]')"

if [ -z "$parametry" ]; then
  echo "nie rozpoznano strumienia audio: $plik" >&2
  exit 1
fi

printf '%s\n' "$parametry"
printf '%s\n' "$czas"
echo "rozmiar=$rozmiar"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `acestep-mp3-codec` · danaco-id-0479 · plik `scripts/parametry-audio.sh`
