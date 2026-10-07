#!/bin/bash
# Arkusz porownawczy ikon: kazda kandydatka w 16, 24 i 48 px obok siebie, z podpisem.
# Uzycie: arkusz_ikon.sh WYNIK.png zestaw:nazwa [zestaw:nazwa ...]
# Kolor: ARKUSZ_KOLOR (domyslnie #1f2937). Wymaga: danaco-ikona, resvg, montage (ImageMagick).
set -euo pipefail
wynik=$1; shift
kolor=${ARKUSZ_KOLOR:-#1f2937}
tmp=$(mktemp -d "${TMPDIR:-/danaco/cache/konta/$USER/tmp}/arkusz.XXXXXX")
trap 'rm -r "$tmp" >/dev/null 2>&1 || true' EXIT
pliki=()
for id in "$@"; do
  n=${id//[:\/]/_}
  for r in 16 24 48; do
    danaco-ikona svg "$id" --rozmiar "$r" --kolor "$kolor" --wyjscie "$tmp/$n-$r.svg" >/dev/null
    resvg "$tmp/$n-$r.svg" "$tmp/$n-$r.png"
  done
  # trzy rozmiary w jednym kafelku, na bialym tle, rozmiar naturalny (bez skalowania)
  magick "$tmp/$n-16.png" "$tmp/$n-24.png" "$tmp/$n-48.png" -background white -alpha remove \
    -bordercolor white -border 6 -gravity center +append "$tmp/$n.png"
  pliki+=(-label "$id" "$tmp/$n.png")
done
montage "${pliki[@]}" -tile 4x -geometry +16+16 -pointsize 12 -background white "$wynik"
echo "arkusz: $wynik ($# ikon)"
