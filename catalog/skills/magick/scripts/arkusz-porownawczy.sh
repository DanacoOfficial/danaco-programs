#!/usr/bin/env bash
# skill: magick · danaco-id: danaco-id-0976 · program: magick · plik: scripts/arkusz-porownawczy.sh
# Arkusz do oceny wzrokiem (potem Read na wyniku): warianty obok siebie z podpisem nazwa · wymiary · rozmiar
# pliku, opcjonalnie wycinek w skali 100% (artefakty kompresji widać tylko tak) i mapa różnic względem pierwszego.
# Użycie: arkusz-porownawczy.sh WYJ.png PLIK [PLIK…]
#   KOLUMNY=3  SZER=520 (szerokość pola)  WYCINEK=240x240+X+Y (obszar oglądany w 100%, współrzędne oryginału)
#   ROZNICE=1 (dodaje drugi rząd: mapa różnic każdego wariantu względem pierwszego pliku, wzmocniona)
set -uo pipefail; export LC_ALL=C
OUT=${1:?wyjście .png}; shift; [ $# -ge 1 ] || { echo "podaj pliki"; exit 2; }
K=${KOLUMNY:-$#}; S=${SZER:-520}
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/arkusz.XXXX")
n=0; PIERWSZY=$1
for f in "$@"; do
  n=$((n+1)); kb=$(( ($(stat -c %s "$f")+512)/1024 ))
  read -r w h < <(magick identify -format '%w %h\n' "$f[0]")
  podpis="$(basename "$f") · ${w}x${h} · ${kb} kB"
  # warianty o różnych wymiarach sprowadzamy do wymiarów pierwszego, żeby wycinek wskazywał to samo miejsce
  if [ -n "${WYCINEK:-}" ]; then
    magick "$f[0]" -auto-orient -resize "$(magick identify -format '%wx%h!' "$PIERWSZY[0]")" -crop "$WYCINEK" +repage \
      -filter point -resize "${S}x" -set label "$podpis" "$T/$(printf %02d $n).png"
  else
    magick "$f[0]" -auto-orient -resize "${S}x${S}>" -set label "$podpis" "$T/$(printf %02d $n).png"
  fi
done
if [ -n "${ROZNICE:-}" ]; then
  m=0
  for f in "$@"; do m=$((m+1))
    magick "$PIERWSZY[0]" \( "$f[0]" -resize "$(magick identify -format '%wx%h!' "$PIERWSZY[0]")" \) -compose difference -composite \
      -colorspace gray -evaluate multiply 8 -negate ${WYCINEK:+-crop "$WYCINEK" +repage} -resize "${S}x${S}>" \
      -set label "różnica ×8: $(basename "$f")" "$T/r$(printf %02d $m).png"
  done
fi
magick montage -font DejaVu-Sans -pointsize 15 -fill '#e8e8e8' -background '#1d1f24' \
  -tile "${K}x" -geometry "${S}x+10+10" "$T"/*.png "$OUT"
rm -r "$T"
magick identify -format 'arkusz %wx%h\n' "$OUT"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `magick` · danaco-id-0976 · plik `scripts/arkusz-porownawczy.sh`
