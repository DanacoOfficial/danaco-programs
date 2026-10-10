#!/bin/sh
# skill: beet
# danaco-id: danaco-id-0488
# program: beet
# plik: scripts/material-testowy.sh
set -eu

if [ "$#" -gt 1 ]; then
    echo "użycie: material-testowy.sh [KATALOG]" >&2
    exit 2
fi
katalog=${1:-.}
mkdir -p "$katalog/zrodlo/album"
cd "$katalog"

znacz() {
    ffmpeg -hide_banner -loglevel error -y -i "$1" -metadata title="$3" -metadata artist="$4" \
        -metadata album="Pieśni Mazowsza" -metadata track="$5" "$2"
}
sox -n -r 44100 -c 2 s1.wav synth 8 sine 200-2000
sox -n -r 44100 -c 2 s2.wav synth 8 square 300-900
znacz s1.wav zrodlo/album/01.mp3 "Zażółć gęślą jaźń" "Kapela Wiślana" 1
znacz s2.wav zrodlo/album/02.mp3 "Drugi" "kapela wiślana" 2
znacz s1.wav zrodlo/album/01-kopia.flac "Zażółć gęślą jaźń" "Kapela Wiślana" 1
rm s1.wav s2.wav

cat > beets.yaml <<KONFIG
directory: $PWD/biblioteka
library: $PWD/biblioteka.db
plugins: duplicates chroma info
import:
  copy: yes
  write: yes
  autotag: no
paths:
  default: \$albumartist/\$album%aunique{}/\$track \$title
  singleton: Single/\$artist - \$title
KONFIG
echo "zrodlo/album: 3 pliki, konfiguracja beets.yaml"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `beet` · danaco-id-0488 · plik `scripts/material-testowy.sh`
