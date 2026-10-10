#!/usr/bin/env bash
# skill: inkscape · danaco-id: danaco-id-0572 · program: inkscape · plik: scripts/eksport-po-id.sh
# Eksport wielu obiektów z jednego SVG (plansza wariantów, sprite ikon) do PNG – po id,
# z kontrolą, że id ma geometrię (inaczej Inkscape pomija je z kodem 0 i bez pliku).
# Użycie: eksport-po-id.sh PLIK.svg KATALOG_WYJ WYSOKOSC_PX [WZORZEC_ID]
#   WZORZEC_ID – wyrażenie ERE dla id (domyślnie: wszystkie obiekty o id spoza „svg*/path*/rect*…”)
set -uo pipefail
F=${1:?SVG}; OUT=${2:?katalog}; H=${3:?wysokość px}; WZ=${4:-}
mkdir -p "$OUT"; n=0; pom=0
lista=$(inkscape "$F" --query-all 2>/dev/null)
# tylko obiekty o niezerowej szerokości i wysokości
while IFS=, read -r id x y w h; do
  [ -z "$id" ] && continue
  if [ -n "$WZ" ]; then [[ "$id" =~ $WZ ]] || continue
  else [[ "$id" =~ ^(svg|path|rect|circle|ellipse|text|tspan|g|use|defs|stop)[0-9]+$ ]] && continue; fi
  if awk -v w="$w" -v h="$h" 'BEGIN{exit !(w>0 && h>0)}'; then
    inkscape "$F" --export-id="$id" --export-id-only -h "$H" --export-filename="$OUT/$id.png" 2>/dev/null
    if [ -s "$OUT/$id.png" ]; then echo "OK    $id → $(magick identify -format '%wx%h' "$OUT/$id.png")"; n=$((n+1))
    else echo "BŁĄD  $id – brak pliku"; pom=$((pom+1)); fi
  else echo "POMIŃ $id – zerowa geometria ($w×$h)"; pom=$((pom+1)); fi
done <<< "$lista"
echo "WYNIK: $n wyeksportowanych, $pom pominiętych"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
