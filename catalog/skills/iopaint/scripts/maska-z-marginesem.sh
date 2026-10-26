#!/bin/sh
# skill: iopaint
# danaco-id: danaco-id-0972
# program: iopaint
# plik: scripts/maska-z-marginesem.sh
set -eu

if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
    echo "użycie: maska-z-marginesem.sh MASKA_WE MASKA_WY [PIKSELE=15]" >&2
    exit 2
fi
margines=${3:-15}
if [ "$margines" -gt 0 ]; then
    magick "$1" -alpha off -colorspace gray -threshold 50% -morphology Dilate "Disk:$margines" -type bilevel "$2"
else
    magick "$1" -alpha off -colorspace gray -threshold 50% -type bilevel "$2"
fi
pokrycie=$(magick "$2" -format '%[fx:mean*100]' info:)
printf 'maska %s: margines %s px, pokrycie kadru %.2f%%\n' "$2" "$margines" "$pokrycie"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `iopaint` · danaco-id-0972 · plik `scripts/maska-z-marginesem.sh`
