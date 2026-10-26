#!/usr/bin/env bash
# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/dostawa.sh
# Użycie: dostawa.sh WEJSCIE.wav CEL [WYJSCIE.wav] [formaty]   (CEL: siec, podklad, film, dzingiel, efekt-ui albo LUFS,SUFIT)
# Mastering przez dostawa.py i opcjonalny eksport do formatów (wav, flac, mp3, ogg, m4a) obok pliku wynikowego.
# Kod 1, gdy cel lub kontrola nie zostały dotrzymane. Eksport stratny dostaje sufit -2 dBTP przez obniżenie poziomu o 1 dB.
set -euo pipefail
katalog=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
we=${1:?Użycie: dostawa.sh WEJSCIE.wav CEL [WYJSCIE.wav] [formaty]}
cel=${2:?Podaj cel}
wy=${3:-${we%.*}-master.wav}
formaty=${4:-wav}
kod=0
python-dzwiek "$katalog/dostawa.py" "$we" "$cel" "$wy" || kod=$?
[[ $kod -eq 0 ]] || exit "$kod"
baza=${wy%.*}
IFS=',' read -r -a lista <<< "$formaty"
for f in "${lista[@]}"; do
  case $f in
    wav) ;;
    flac) ffmpeg -v error -y -i "$wy" -c:a flac "$baza.flac" ;;
    mp3) ffmpeg -v error -y -i "$wy" -af volume=-1dB -c:a libmp3lame -q:a 0 "$baza.mp3" ;;
    ogg) ffmpeg -v error -y -i "$wy" -af volume=-1dB -c:a libvorbis -q:a 8 "$baza.ogg" ;;
    m4a) ffmpeg -v error -y -i "$wy" -af volume=-1dB -c:a aac -b:a 256k "$baza.m4a" ;;
    *) echo "Nieznany format: $f" >&2; exit 2 ;;
  esac
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/dostawa.sh`
