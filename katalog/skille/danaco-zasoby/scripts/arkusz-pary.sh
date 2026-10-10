#!/bin/bash
# skill: danaco-zasoby
# danaco-id: danaco-id-0100
# program: danaco-zasoby
# plik: scripts/arkusz-pary.sh
#
# Arkusz pary krojów: nagłówek i tekst ciągły z polskimi znakami na tle i w kolorze projektu.
# Użycie: arkusz-pary.sh WYJSCIE.png KROJ_NAGLOWKA KROJ_TEKSTU "Nagłówek" [TLO] [KOLOR] [OSIE_NAGLOWKA]
# OSIE_NAGLOWKA np. wght=700,opsz=96 (krój zmienny; bez osi ImageMagick bierze instancję domyślną).
set -eu
[ $# -ge 4 ] || { echo "użycie: $0 WYJSCIE.png KROJ_NAGLOWKA KROJ_TEKSTU \"Nagłówek\" [TLO] [KOLOR] [OSIE]" >&2; exit 2; }
WY=$1; NAGL=$2; TEKST=$3; HASLO=$4; TLO=${5:-#f4efe6}; KOLOR=${6:-#1d1a17}; OSIE=${7:-}
ROB=$(mktemp -d "${TMPDIR:-/tmp}/arkusz-pary.XXXXXX")
trap 'rm -rf "$ROB"' EXIT
if [ -n "$OSIE" ]; then
  fonttools varLib.instancer "$NAGL" ${OSIE//,/ } -o "$ROB/naglowek.ttf" >/dev/null 2>&1
  NAGL=$ROB/naglowek.ttf
fi
AKAPIT="Zażółć gęślą jaźń: każdy akapit czyta się w jednej linii wzroku, gdy ma 60–75 znaków w wierszu. Liczby „1 240 zł”, 17:45 i 2026 — bez zlepów i dziur."
magick -size 1600x860 "xc:$TLO" \
  -font "$NAGL" -fill "$KOLOR" -pointsize 150 -gravity NorthWest -annotate +80+70 "$HASLO" \
  -font "$NAGL" -pointsize 54 -annotate +80+270 "Zażółć gęślą jaźń 0123456789" \
  \( -size 1000x330 -background none -font "$TEKST" -fill "$KOLOR" -pointsize 34 -interline-spacing 12 "caption:$AKAPIT" \) -gravity NorthWest -geometry +80+400 -composite \
  -font "$TEKST" -pointsize 20 -fill "$KOLOR" -annotate +80+770 "tekst: $(basename "$TEKST")   nagłówek: $(basename "$NAGL")   tło $TLO   tusz $KOLOR" \
  "$WY"
echo "arkusz: $WY"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-zasoby` · danaco-id-0100 · plik `scripts/arkusz-pary.sh`
