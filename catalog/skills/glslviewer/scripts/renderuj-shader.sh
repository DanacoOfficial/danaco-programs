#!/bin/bash
# skill: glslviewer · danaco-id: danaco-id-0565 · program: glslViewer · plik: scripts/renderuj-shader.sh
# Render shadera GLSL do PNG bez okna z kontrolą błędów kompilacji; kod 0 tylko, gdy shader się skompilował i PNG ma więcej niż jeden kolor.
# Użycie: renderuj-shader.sh shader.frag wynik.png [szerokość] [wysokość] [flagi -D...]  (flagi: -DDITHER, -DOKLAB; -D przyjmuje tylko flagi bez wartości)
set -uo pipefail
shader=${1:?użycie: renderuj-shader.sh shader.frag wynik.png [szerokość] [wysokość] [flagi -D…]}
wynik=${2:?brak pliku wynikowego}
szer=${3:-1920}
wys=${4:-1080}
shift $(( $# < 4 ? $# : 4 ))
[ -f "$shader" ] || { echo "BŁĄD: brak pliku $shader (glslViewer utworzyłby domyślny shader i zwrócił kod 0)" >&2; exit 2; }
rm -f "$wynik"
log=$(env -u DISPLAY LP_NUM_THREADS=8 nice -n 19 timeout 120 glslViewer "$shader" "$@" --headless -w "$szer" -h "$wys" -E "screenshot,$wynik" 2>&1)
if echo "$log" | grep -qi "error"; then
  echo "BŁĄD kompilacji shadera:" >&2
  echo "$log" | grep -i -B1 -A3 "error" | head -20 >&2
  exit 1
fi
[ -s "$wynik" ] || { echo "BŁĄD: brak pliku $wynik" >&2; exit 1; }
kolory=$(magick "$wynik" -format '%k' info:)
echo "OK $wynik $(magick identify -format '%wx%h' "$wynik"), kolorów: $kolory"
[ "$kolory" -gt 1 ] || { echo "BŁĄD: jednolity obraz, shader prawdopodobnie nie działa" >&2; exit 1; }
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
