#!/usr/bin/env bash
# skill: logo3d
# danaco-id: danaco-id-0021
# program: logo3d
# plik: scripts/przygotuj-svg-3d.sh
#
# Użycie: przygotuj-svg-3d.sh WEJ.svg WYJ.svg
# Zamienia tekst na krzywe i obrysy na wypełnienia, przycina do rysunku i raportuje to, co importer
# SVG Blendera pominie (tekst, obrysy, gradienty, obrazy, filtry, maski) albo zepsuje (nakładające się
# kształty dają współpłaszczyznowe ściany i migotanie).
set -uo pipefail
IN=${1:?wejście}; OUT=${2:?wyjście}
inkscape "$IN" --actions="select-all:all;object-stroke-to-path;export-filename:$OUT;export-plain-svg;export-text-to-path;export-area-drawing;export-do" 2>/dev/null
[ -s "$OUT" ] || { echo "BŁĄD: Inkscape nie zapisał $OUT"; exit 1; }
c() { /usr/bin/grep -o -E "$1" "$OUT" | wc -l; }
echo "ścieżki: $(c '<path') | <text>: $(c '<text') | obrysy (stroke-width): $(c 'stroke-width') | gradienty: $(c '<(linear|radial)Gradient') | <image>: $(c '<image') | maski/filtry: $(c '<(mask|filter)')"
[ "$(c '<image')" -gt 0 ] && echo "UWAGA: <image> – raster nie stanie się bryłą; najpierw wektoryzacja (skill inkscape)"
[ "$(c '<(linear|radial)Gradient')" -gt 0 ] && echo "INFO: gradienty zostaną zastąpione jednym materiałem logo3d"
# nakładanie się prostokątów otaczających ścieżek (heurystyka z-fighting)
inkscape "$OUT" --query-all 2>/dev/null | awk -F, '
  NR>1 && $1 ~ /^(path|rect|circle|ellipse|polygon)/ {n++; id[n]=$1; x1[n]=$2; y1[n]=$3; x2[n]=$2+$4; y2[n]=$3+$5}
  END { k=0; for(i=1;i<=n;i++) for(j=i+1;j<=n;j++) {
          ox=(x2[i]<x2[j]?x2[i]:x2[j])-(x1[i]>x1[j]?x1[i]:x1[j]); oy=(y2[i]<y2[j]?y2[i]:y2[j])-(y1[i]>y1[j]?y1[i]:y1[j]);
          if (ox>0.5 && oy>0.5) { k++; if (k<=5) printf "UWAGA: %s i %s nakładają się prostokątami (%.0fx%.0f) – jeśli kształty się przykrywają: path-union lub path-difference\n", id[i], id[j], ox, oy } }
        if (k==0) print "OK: brak nakładających się elementów"; else if (k>5) printf "… razem %d par\n", k }'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `logo3d` · danaco-id-0021 · plik `scripts/przygotuj-svg-3d.sh`
