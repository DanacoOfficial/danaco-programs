#!/usr/bin/env bash
# skill: .
# danaco-id: danaco-id-0997
# program: vips
# plik: scripts/znak-wodny.sh
# Znak wodny z tekstem w prawym dolnym rogu zdjęcia: vips text renderuje czarny napis na
# przezroczystym tle, linear zmienia go na biały z zadanym kryciem, composite2 nakłada go z marginesem.
# Użycie: znak-wodny.sh WEJSCIE WYJSCIE "TEKST" [KRÓJ="Sans Bold 14"] [KRYCIE=0.6] [MARGINES=24]
set -euo pipefail
WE=${1:?wejście}; WY=${2:?wyjście}; TEKST=${3:?tekst}
KROJ=${4:-Sans Bold 14}; KRYCIE=${5:-0.6}; M=${6:-24}
T=$(mktemp -d "${TMPDIR:-/tmp}/znak.XXXXXX"); trap 'rm -r "$T"' EXIT
vips text "$T/napis.v" "$TEKST" --font "$KROJ" --dpi 144 --rgba
vips linear "$T/napis.v" "$T/bialy.v" "0 0 0 $KRYCIE" "255 255 255 0" --uchar
W=$(vipsheader -f width "$WE"); H=$(vipsheader -f height "$WE")
w=$(vipsheader -f width "$T/bialy.v"); h=$(vipsheader -f height "$T/bialy.v")
X=$(( W - w - M )); Y=$(( H - h - M ))
if [ "$X" -lt 0 ] || [ "$Y" -lt 0 ]; then echo "napis ${w}x${h} nie mieści się w ${W}x${H}" >&2; exit 2; fi
vips composite2 "$WE" "$T/bialy.v" "$WY" over --x "$X" --y "$Y"
echo "znak wodny ${w}x${h} na pozycji +$X+$Y: $WY"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `.` · danaco-id-0997 · plik `scripts/znak-wodny.sh`
