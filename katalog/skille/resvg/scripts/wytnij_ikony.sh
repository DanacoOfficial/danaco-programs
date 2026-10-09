#!/usr/bin/env bash
# Wycina wszystkie elementy z atrybutem id z jednego pliku SVG do osobnych PNG.
# Użycie: wytnij_ikony.sh arkusz.svg katalog-wyjsciowy [szerokosc_px]
set -euo pipefail

RESVG=/danaco-nexus/danaco-programs/bin/resvg
SRC="${1:?podaj plik SVG źródłowy}"
OUT="${2:?podaj katalog wyjściowy}"
WIDTH="${3:-128}"

mkdir -p "$OUT"

"$RESVG" --query-all "$SRC" | while IFS=',' read -r id x y w h; do
  [ -z "$id" ] && continue
  echo "eksport: $id (${w}x${h} pt)"
  "$RESVG" --export-id "$id" --export-area-page -w "$WIDTH" "$SRC" "$OUT/$id.png"
done

echo "gotowe: $(ls "$OUT" | wc -l) plikow w $OUT"
