#!/usr/bin/env bash
# skill: inkscape · danaco-id: danaco-id-0572 · program: inkscape · plik: scripts/wektoryzuj-kolory.sh
# Wektoryzacja logo WIELOBARWNEGO: kwantyzacja do N barw → maska każdej barwy → potrace →
# jedno SVG (warstwy od najjaśniejszej). Kontrola: render SVG vs wejście (RMSE) + podgląd obok siebie.
# Użycie: wektoryzuj-kolory.sh WEJ.png WYJ.svg [PALETA|N_BARW=4] [TURDSIZE=6]
#   PALETA – barwy marki z tłem, np. "#FFFFFF,#2E7D4F,#1E2A23" (NAJLEPIEJ: barwy dokładne, piksele
#            przypisane do najbliższej); N_BARW – liczba barw z tłem do wyznaczenia automatycznie
#            (k-średnie; barwy wyjdą uśrednione z antyaliasingu – potem popraw je na wzorcowe).
# Gradienty/cienie nie przejdą (to kształty płaskie) – takie logo odtwarza się ręcznie w SVG.
set -uo pipefail
IN=${1:?wejście}; OUT=${2:?wyjście.svg}; N=${3:-4}; TS=${4:-6}
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/wektk.XXXX")
w=$(magick identify -format '%w' "$IN"); sk=100; [ "$w" -lt 1500 ] && sk=$(( (1500*100 + w - 1)/w ))
# 1) płaskie barwy: tło białe, powiększenie, lekkie rozmycie (antyaliasing → mniej „schodków”), kwantyzacja bez ditheringu
if [[ "$N" == \#* ]]; then
  IFS=, read -ra KOL <<< "$N"; args=(); for c in "${KOL[@]}"; do args+=("xc:$c"); done
  magick "${args[@]}" +append "$T/paleta.png"
  magick "$IN" -background white -alpha remove -resize "${sk}%" -blur 0x1 +dither -remap "$T/paleta.png" "$T/q.png"
else
  magick "$IN" -background white -alpha remove -resize "${sk}%" -blur 0x1 -kmeans "$N" +dither -colors "$N" "$T/q.png"
fi
read -r W H < <(magick identify -format '%w %h' "$T/q.png")
# 2) paleta posortowana od najjaśniejszej (tło) do najciemniejszej
mapfile -t PAL < <(magick "$T/q.png" -format %c histogram:info: | sed -E 's/.*(#[0-9A-F]{6}).*/\1/' | \
  while read -r c; do echo "$(magick xc:"$c" -colorspace Gray -format '%[fx:mean]' info:) $c"; done | sort -rn | cut -d' ' -f2)
{
  echo "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 $W $H\" width=\"$W\" height=\"$H\">"
  for i in "${!PAL[@]}"; do
    c=${PAL[$i]}; [ "$i" -eq 0 ] && continue   # najjaśniejsza = tło → pomijamy (przezroczyste)
    magick "$T/q.png" -fill black -opaque "$c" -fill white +opaque black "$T/m$i.pbm"
    potrace "$T/m$i.pbm" -s -t "$TS" -a 1 -O 0.2 -C "$c" -o "$T/p$i.svg"
    # wyciągnij <g ...>…</g> z wyniku potrace (zawiera transformację do układu bitmapy)
    sed -n '/<g /,/<\/g>/p' "$T/p$i.svg"
  done
  echo "</svg>"
} > "$OUT"
resvg -w "$W" -h "$H" --background white "$OUT" "$T/r.png" 2>/dev/null
magick "$IN" -background white -alpha remove -resize "${W}x${H}!" "$T/o.png"
rmse=$(magick compare -metric RMSE "$T/o.png" "$T/r.png" null: 2>&1 | sed -E 's/.*\(([0-9.e-]+)\).*/\1/')
echo "barwy (bez tła): ${PAL[*]:1}"
echo "SVG: $(stat -c %s "$OUT") B, ścieżek: $(/usr/bin/grep -c '<path' "$OUT")"
echo "RMSE render vs wejście: $(awk -v r="$rmse" 'BEGIN{printf "%.2f", r*100}')% (płaskie logo: dobrze < 4%; > 8% – zła liczba barw)"
magick "$T/o.png" "$T/r.png" +append -resize 1200x "${OUT%.svg}-porownanie.png"
echo "podgląd: ${OUT%.svg}-porownanie.png (lewo wejście, prawo wektor)"
rm -r "$T" >/dev/null 2>&1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
