#!/bin/sh
# skill: blenderproc
# danaco-id: danaco-id-0011
# program: blenderproc
# plik: scripts/wejscia-wizytowki.sh
#
# Użycie: wejscia-wizytowki.sh [katalog]
# Tworzy w katalogu (domyślnie bieżącym) komplet wejść dla sceny `mockup wizytowka`
# w proporcji 85:55: front.png (biała karta z czerwonym blokiem), tyl.png (ciemna
# karta) i folia.png (czysta maska: biel = folia, czerń = papier).
set -e
katalog="${1:-.}"
mkdir -p "$katalog"
magick -size 1700x1100 xc:white -fill '#E30613' -draw 'rectangle 100,100 800,550' "$katalog/front.png"
magick -size 1700x1100 xc:'#202020' "$katalog/tyl.png"
magick -size 1700x1100 xc:black -fill white -draw 'rectangle 100,100 800,550' "$katalog/folia.png"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blenderproc` · danaco-id-0011 · plik `scripts/wejscia-wizytowki.sh`
