#!/bin/sh
# skill: python-awatar-facefusion
# danaco-id: danaco-id-1156
# program: python-awatar-facefusion
# plik: scripts/przygotuj-wejscie.sh
#
# Tworzy w bieżącym katalogu materiał próbny bez wizerunku żyjącej osoby:
#   portret.png - portret z assets/portret.jpg (obraz w domenie publicznej), 288x384
#   glos.wav    - krótka wypowiedź syntezatora espeak-ng (16 kHz, mono)
#   film.mp4    - 1 s filmu z portretu (10 kl./s) ze ścieżką glos.wav
# Użycie: sh "$SKILL_DIR/scripts/przygotuj-wejscie.sh"
set -eu
katalog_skryptu=$(cd "$(dirname "$0")" && pwd)
portret_zrodlowy="$katalog_skryptu/../assets/portret.jpg"

ffmpeg -v error -y -i "$portret_zrodlowy" portret.png
espeak-ng -v pl -w glos-22k.wav 'Dzień dobry'
ffmpeg -v error -y -i glos-22k.wav -ar 16000 -ac 1 glos.wav
ffmpeg -v error -y -loop 1 -i portret.png -i glos.wav -t 1 -r 10 \
  -map 0:v -map 1:a -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest film.mp4
echo "wejscie-gotowe portret.png glos.wav film.mp4"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-facefusion` · danaco-id-1156 · plik `scripts/przygotuj-wejscie.sh`
