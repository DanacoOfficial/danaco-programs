#!/bin/bash
# skill: danaco-assets
# danaco-id: danaco-id-0100
# program: danaco-assets
# plik: scripts/arkusz-zdjec.sh
#
# Arkusz kandydatów na zdjęcia z lokalnego zbioru: miniatury z podpisem identyfikatora, do oceny wzrokiem (Read).
# Użycie: arkusz-zdjec.sh WYJSCIE.png ID [ID ...]   (identyfikatory z `zdjecia-szukaj`)
# Miniatury służą wyłącznie do wyboru; na stronę wydaje zdjęcie `zdjecia-szukaj --pobierz`.
set -eu
[ $# -ge 2 ] || { echo "użycie: $0 WYJSCIE.png ID [ID ...]" >&2; exit 2; }
PODGLAD=/danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad
WY=$1; shift
PLIKI=()
for id in "$@"; do
  [ -r "$PODGLAD/$id.jpg" ] || { echo "brak miniatury: $id" >&2; exit 1; }
  PLIKI+=("$PODGLAD/$id.jpg")
done
magick montage -label '%t' "${PLIKI[@]}" -tile 3x -geometry 520x347+12+12 -background '#f4f1ea' -fill '#1d1a17' -pointsize 18 "$WY"
echo "arkusz: $WY (${#PLIKI[@]} zdjęć)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-assets` · danaco-id-0100 · plik `scripts/arkusz-zdjec.sh`
