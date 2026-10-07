#!/bin/sh
# skill: mockup
# danaco-id: danaco-id-0022
# program: mockup
# plik: scripts/wejscia-wizytowki.sh
#
# Użycie: wejscia-wizytowki.sh [katalog]
# Tworzy front.png (biała karta z czerwonym blokiem), tyl.png (ciemna karta)
# i folia.png (maska: biel to folia, czerń to papier) w proporcji 85:55.
set -e
katalog="${1:-.}"
mkdir -p "$katalog"
magick -size 1700x1100 xc:white -fill '#E30613' -draw 'rectangle 100,100 800,550' "$katalog/front.png"
magick -size 1700x1100 xc:'#202020' "$katalog/tyl.png"
magick -size 1700x1100 xc:black -fill white -draw 'rectangle 100,100 800,550' "$katalog/folia.png"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mockup` · danaco-id-0022 · plik `scripts/wejscia-wizytowki.sh`
