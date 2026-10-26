#!/usr/bin/env bash
# skill: pymatting
# danaco-id: danaco-id-0984
# program: pymatting
# plik: scripts/trimapa-z-maski.sh
# Trimapa dla pymatting z maski (np. rembg -om): erozja daje pewny obiekt (biały), dylatacja
# wyznacza pas niepewny (szary 50%), reszta to pewne tło (czarne).
# Użycie: trimapa-z-maski.sh MASKA.png TRIMAPA.png [PROMIEŃ_PASA=4]
# Szerszy pas (8–15 px) dla włosów i futra, węższy (2–4 px) dla twardych krawędzi.
set -euo pipefail
MASKA=${1:?maska}; WY=${2:?trimapa}; R=${3:-4}
T=$(mktemp -d "${TMPDIR:-/tmp}/trimapa.XXXXXX"); trap 'rm -r "$T"' EXIT
magick "$MASKA" -colorspace Gray -threshold 50% "$T/bin.png"
magick "$T/bin.png" -morphology Erode "Disk:$R" "$T/obiekt.png"
magick "$T/bin.png" -morphology Dilate "Disk:$R" "$T/zasieg.png"
magick "$T/zasieg.png" -fill gray50 -opaque white \( "$T/obiekt.png" -transparent black \) -composite \
  -colorspace Gray "$WY"
magick "$WY" -format "trimapa %wx%h, poziomy szarości: %k\n" info:

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pymatting` · danaco-id-0984 · plik `scripts/trimapa-z-maski.sh`
