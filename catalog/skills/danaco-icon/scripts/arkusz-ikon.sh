#!/bin/bash
# skill: danaco-icon
# danaco-id: danaco-id-0095
# program: danaco-icon
# plik: scripts/arkusz-ikon.sh
#
# Arkusz porównawczy ikon: każda kandydatka w 16, 24 i 48 px obok siebie, z podpisem.
# Użycie: arkusz-ikon.sh WYNIK.png zestaw:nazwa [zestaw:nazwa ...]
# Kolor: ARKUSZ_KOLOR (domyślnie #1f2937). Wymaga: danaco-icon, resvg, montage (ImageMagick).
set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "użycie: arkusz-ikon.sh WYNIK.png zestaw:nazwa [zestaw:nazwa ...]" >&2
  exit 2
fi

wynik=$1
shift
kolor=${ARKUSZ_KOLOR:-#1f2937}
katalog_roboczy=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/arkusz.XXXXXX")
trap 'rm -r "$katalog_roboczy" >/dev/null 2>&1 || true' EXIT

kafelki=()
for ikona in "$@"; do
  nazwa=${ikona//[:\/]/_}
  for rozmiar in 16 24 48; do
    danaco-icon svg "$ikona" --rozmiar "$rozmiar" --kolor "$kolor" --wyjscie "$katalog_roboczy/$nazwa-$rozmiar.svg" >/dev/null
    resvg "$katalog_roboczy/$nazwa-$rozmiar.svg" "$katalog_roboczy/$nazwa-$rozmiar.png"
  done
  magick "$katalog_roboczy/$nazwa-16.png" "$katalog_roboczy/$nazwa-24.png" "$katalog_roboczy/$nazwa-48.png" \
    -background white -alpha remove -bordercolor white -border 6 -gravity center +append "$katalog_roboczy/$nazwa.png"
  kafelki+=(-label "$ikona" "$katalog_roboczy/$nazwa.png")
done

montage "${kafelki[@]}" -tile 4x -geometry +16+16 -pointsize 12 -background white "$wynik"
echo "arkusz: $wynik ($# ikon)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-icon` · danaco-id-0095 · plik `scripts/arkusz-ikon.sh`
