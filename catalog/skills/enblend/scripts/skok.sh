#!/bin/bash
# skill: enblend
# danaco-id: danaco-id-0962
# program: enblend
# plik: scripts/skok.sh
# Widoczność szwu pionowego: największa różnica średniej jasności sąsiednich kolumn w zakresie OD..DO.
# Szew bez wyrównania jasności daje skok wyraźnie większy niż sama treść zdjęcia.
#   skok.sh PLIK OD DO
set -euo pipefail
plik=${1:?podaj plik}; od=${2:?od kolumny}; do_kolumny=${3:?do kolumny}
szer=$(magick identify -format '%w' "$plik")
magick "$plik" -alpha off -colorspace Gray -scale "${szer}x1!" -depth 8 txt:- |
  awk -F'[,: ()]+' -v od="$od" -v koniec="$do_kolumny" -v plik="$plik" '
    NR > 1 { v[$1] = $3 }
    END {
      m = 0; mx = od
      for (x = od; x <= koniec; x++) { d = v[x] - v[x - 1]; if (d < 0) d = -d; if (d > m) { m = d; mx = x } }
      printf "%s: skok %d przy x=%d\n", plik, m, mx
    }'
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `enblend` · danaco-id-0962 · plik `scripts/skok.sh`
