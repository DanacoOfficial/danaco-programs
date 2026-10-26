#!/bin/sh
# skill: hb-view
# danaco-id: danaco-id-0569
# program: hb-view
# plik: scripts/porownaj-kroje.sh
# Plansza porównania krojów: ten sam napis marki w każdym kandydacie, pod podpisem z nazwą pliku,
# jeden pod drugim w jednym PNG. Opcjonalnie na górze wzór (wycinek logo klienta) do rozpoznania kroju.
# Użycie: porownaj-kroje.sh plansza.png "Napis" KROJ1 [KROJ2 ...]
# Zmienne: ROZMIAR (96), OSIE (np. wght=700), CECHY (np. ss01), TLO (FFFFFF), KOLOR (000000),
#          WZOR (plik PNG ze wzorem), PODPIS_KROJ (krój podpisów, domyślnie DejaVu Sans).
set -eu
[ $# -ge 3 ] || { echo "użycie: $0 plansza.png \"Napis\" KROJ1 [KROJ2 ...]" >&2; exit 2; }
wynik=$1; napis=$2; shift 2
podpis=${PODPIS_KROJ:-/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf}
robocze=$(mktemp -d "${TMPDIR:-/tmp}/porownaj-kroje.XXXXXX")
trap 'rm -r "$robocze"' EXIT
n=0
if [ -n "${WZOR:-}" ]; then
  hb-view --font-size=18 --margin=8 -o "$robocze/0-podpis.png" "$podpis" "wzór: $(basename "$WZOR")"
  magick "$WZOR" -resize "x${ROZMIAR:-96}" -bordercolor white -border 16 "$robocze/0-probka.png"
  magick "$robocze/0-podpis.png" "$robocze/0-probka.png" -background white -gravity West -append "$robocze/karta-000.png"
fi
for kroj in "$@"; do
  n=$((n + 1))
  set -- --font-size="${ROZMIAR:-96}" --background="${TLO:-FFFFFF}" --foreground="${KOLOR:-000000}"
  [ -n "${OSIE:-}" ] && set -- "$@" --variations="$OSIE"
  [ -n "${CECHY:-}" ] && set -- "$@" --features="$CECHY"
  hb-view "$@" -o "$robocze/$n-probka.png" "$kroj" "$napis"
  hb-view --font-size=18 --margin=8 -o "$robocze/$n-podpis.png" "$podpis" "$(basename "$kroj")"
  magick "$robocze/$n-podpis.png" "$robocze/$n-probka.png" -background white -gravity West -append \
    "$robocze/karta-$(printf %03d "$n").png"
done
magick "$robocze"/karta-*.png -background white -gravity North -splice 0x12 -gravity West -append "$wynik"
echo "$wynik: $n krojów, $(magick identify -format '%wx%h' "$wynik") px"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hb-view` · danaco-id-0569 · plik `scripts/porownaj-kroje.sh`
