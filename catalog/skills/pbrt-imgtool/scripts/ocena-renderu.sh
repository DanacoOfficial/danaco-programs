#!/usr/bin/env bash
# skill: pbrt-imgtool
# danaco-id: danaco-id-0026
# program: pbrt-imgtool
# plik: scripts/ocena-renderu.sh
# Ocenia render EXR przed obróbką: jasność maksymalna i średnia, udział pikseli ponad biel, ryzyko świetlików
# i zalecane opcje convert. Użycie: ocena-renderu.sh RENDER.exr   (kod 0 zawsze, wynik na stdout)
set -euo pipefail
export LC_ALL=C
[ $# -eq 1 ] && [ -f "$1" ] || { echo "użycie: ocena-renderu.sh RENDER.exr" >&2; exit 2; }
roboczy=$(mktemp -d "${TMPDIR:-/tmp}/ocena-renderu.XXXXXX")
trap 'rm -rf "$roboczy"' EXIT
pbrt-imgtool info "$1" > "$roboczy/info.txt" 2>&1
rozdzielczosc=$(grep -m1 -o 'resolution ([0-9]*, [0-9]*)' "$roboczy/info.txt" | tr -d 'a-z() ' | tr ',' ' ')
pbrt-imgtool convert --outfile "$roboczy/obcieta.png" "$1" > "$roboczy/convert.txt" 2>&1 || true
obciete=$(grep -ao '[0-9]* out of gamut' "$roboczy/convert.txt" | head -n 1 | cut -d' ' -f1 || true)
obciete=${obciete:-0}
read -r szer wys <<< "$rozdzielczosc"
awk -v obciete="$obciete" -v szer="$szer" -v wys="$wys" '
/^[[:space:]]+[RGB]: min/ { for (i = 1; i <= NF; i++) { if ($i == "max") m = $(i + 1); if ($i == "avg") a = $(i + 1) }
  if (m + 0 > maks + 0) maks = m; srednia += a / 3 }
END {
  udzial = 100 * obciete / (3 * szer * wys); stosunek = (srednia > 0) ? maks / srednia : 0
  printf "rozdzielczosc %dx%d, maksimum %.2f, srednia %.3f, maksimum/srednia %.1f\n", szer, wys, maks, srednia, stosunek
  printf "skladowe powyzej bieli: %.2f%% (bez mapowania obciete do 1)\n", udzial
  zalecenie = "convert --outfile wynik.png"
  if (udzial > 0.5 || maks > 2) zalecenie = "convert --aces-filmic --outfile wynik.png"
  if (stosunek > 60) zalecenie = "convert --aces-filmic --despike " int(maks / 4 + 1) " --outfile wynik.png"
  if (stosunek > 60) print "ryzyko swietlikow: wysokie maksimum wobec sredniej"
  print "zalecenie: pbrt-imgtool " zalecenie
}' "$roboczy/info.txt"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pbrt-imgtool` · danaco-id-0026 · plik `scripts/ocena-renderu.sh`
