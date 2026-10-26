#!/usr/bin/env bash
# skill: pbrt-imgtool
# danaco-id: danaco-id-0026
# program: pbrt-imgtool
# plik: scripts/bloom-z-progiem.sh
# Dodaje poświatę (bloom) do renderu z progiem liczonym jako ułamek maksymalnej jasności, żeby polecenie nie zostało bez wyniku.
# Użycie: bloom-z-progiem.sh RENDER.exr WYNIK.exr [UŁAMEK_MAKSIMUM=0.8] [SKALA=0.3]
set -euo pipefail
export LC_ALL=C
[ $# -ge 2 ] && [ $# -le 4 ] && [ -f "$1" ] || { echo "użycie: bloom-z-progiem.sh RENDER.exr WYNIK.exr [UŁAMEK] [SKALA]" >&2; exit 2; }
ulamek=${3:-0.8}
skala=${4:-0.3}
maksimum=$(pbrt-imgtool info "$1" 2>&1 | awk '/^[[:space:]]+[RGB]: min/ { for (i = 1; i <= NF; i++) if ($i == "max" && $(i + 1) + 0 > m) m = $(i + 1) + 0 } END { print m + 0 }')
prog=$(awk -v m="$maksimum" -v u="$ulamek" 'BEGIN { printf "%.6f", m * u }')
echo "maksimum $maksimum, próg $prog"
pbrt-imgtool bloom --level "$prog" --scale "$skala" --outfile "$2" "$1" > /dev/null 2>&1 || true
[ -s "$2" ] || { echo "BŁĄD: bloom nie zapisał wyniku (próg $prog)" >&2; exit 1; }
echo "zapisano $2"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pbrt-imgtool` · danaco-id-0026 · plik `scripts/bloom-z-progiem.sh`
