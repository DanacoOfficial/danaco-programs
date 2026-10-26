#!/bin/bash
# skill: vpype-vsketch · danaco-id: danaco-id-0623 · program: vpype-vsketch · plik: scripts/przygotuj-do-plotera.sh
# Czyści i optymalizuje SVG liniowy pod ploter: scala końce linii, upraszcza, sortuje trasę pisaka (2-opt), kadruje na stronie i podaje przejazdy pen-up przed i po.
# Użycie: przygotuj-do-plotera.sh WE.svg WY.svg [format=a4] [margines=10mm] [tolerancja=0.02mm]; kod 0 tylko, gdy wynik mieści się na stronie.
set -uo pipefail
we=${1:?użycie: przygotuj-do-plotera.sh WE.svg WY.svg [format] [margines] [tolerancja]}
wy=${2:?brak pliku wyjściowego}
format=${3:-a4}
margines=${4:-10mm}
tol=${5:-0.02mm}
[ -f "$we" ] || { echo "BŁĄD: brak pliku $we" >&2; exit 2; }
pen_up() { vpype-vsketch read "$1" stat 2>&1 | awk '/Pen-up length/{print $3; exit}'; }
przed=$(pen_up "$we")
vpype-vsketch read "$we" linemerge -t "$tol" linesimplify -t "$tol" reloop linesort --two-opt layout --fit-to-margins "$margines" "$format" write "$wy" 2>&1 | grep -iE "error|exception" && exit 1
[ -s "$wy" ] || { echo "BŁĄD: brak pliku $wy" >&2; exit 1; }
po=$(pen_up "$wy")
echo "pen-up przed: $przed px, po: $po px"
awk -v a="$przed" -v b="$po" 'BEGIN{ if (a > 0) printf "skrócenie przejazdów: %.1f%%\n", 100 * (a - b) / a }'
vpype-vsketch read "$wy" stat 2>&1 | awk '/Path count/{print "ścieżek: " $3; exit}'
echo "OK $wy"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
