#!/bin/sh
# skill: rawtherapee-cli
# danaco-id: danaco-id-0989
# program: rawtherapee-cli
# plik: scripts/kontrola.sh
set -eu

if [ "$#" -lt 1 ]; then
    echo "użycie: kontrola.sh OBRAZ… (jasność 0–255, odsetek prawie białych, średnie R G B)" >&2
    exit 2
fi
tmp=$(mktemp -d "${TMPDIR:-/tmp}/kontrola.XXXXXX")
trap 'rm -r "$tmp"' EXIT
for obraz in "$@"; do
    vips thumbnail "$obraz" "$tmp/m.png" 600
    jasnosc=$(LC_ALL=C vips avg "$tmp/m.png")
    jasne=$(magick "$tmp/m.png" -colorspace Gray -threshold 99% -format '%[fx:mean*100]' info:)
    rgb=$(magick "$tmp/m.png" -format '%[fx:round(mean.r*255)] %[fx:round(mean.g*255)] %[fx:round(mean.b*255)]' info:)
    printf '%s jasnosc=%.0f jasne%%=%.2f RGB=%s\n' "$obraz" "$jasnosc" "$jasne" "$rgb"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rawtherapee-cli` · danaco-id-0989 · plik `scripts/kontrola.sh`
