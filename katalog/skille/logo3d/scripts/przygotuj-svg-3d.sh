#!/usr/bin/env bash
# SVG → SVG gotowy do wyciągnięcia w 3D (logo3d / Blender): tekst → krzywe, obrysy → kontury,
# plain SVG przycięty do rysunku + diagnoza rzeczy, które importer Blendera zgubi lub zepsuje.
# Użycie: przygotuj-svg-3d.sh WEJ.svg WYJ.svg
# Importer SVG Blendera bierze tylko WYPEŁNIENIA ścieżek: <text>, stroke, gradienty, <image>, filtry
# i maski są tracone; nakładające się kształty dają współpłaszczyznowe bryły (migotanie, z-fighting).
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
