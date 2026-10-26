#!/bin/bash
# skill: vpype-vsketch · danaco-id: danaco-id-0623 · program: vpype-vsketch · plik: scripts/arkusz-siatka.sh
# Składa N kopii wzoru SVG na jednej stronie w siatce: arkusz-siatka.sh WZOR.svg WY.svg KOLUMNY WIERSZE ROZMIAR_KOMÓRKI [format=a5]
# Przykład: arkusz-siatka.sh wzor.svg arkusz.svg 2 2 6cm a5 (4 kopie 6×6 cm w odstępie 7 cm, wyśrodkowane na A5).
set -uo pipefail
wzor=${1:?użycie: arkusz-siatka.sh WZOR.svg WY.svg KOLUMNY WIERSZE ROZMIAR_KOMÓRKI [format]}
wy=${2:?brak pliku wyjściowego}
kol=${3:?brak liczby kolumn}
wie=${4:?brak liczby wierszy}
komorka=${5:?brak rozmiaru komórki, np. 6cm}
format=${6:-a5}
[ -f "$wzor" ] || { echo "BŁĄD: brak pliku $wzor" >&2; exit 2; }
liczba=${komorka%%[a-z]*}
jednostka=${komorka#"$liczba"}
odstep=$(awk -v l="$liczba" 'BEGIN{printf "%.2f", l + 1}')$jednostka
vpype-vsketch grid -o "$odstep" "$odstep" "$kol" "$wie" read "$wzor" scaleto "$komorka" "$komorka" end layout "$format" linesort write "$wy" 2>&1 | grep -iE "error|exception" && exit 1
[ -s "$wy" ] || { echo "BŁĄD: brak pliku $wy" >&2; exit 1; }
echo "OK $wy ($(vpype-vsketch read "$wy" stat 2>&1 | awk '/Path count/{print $3; exit}') ścieżek)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
