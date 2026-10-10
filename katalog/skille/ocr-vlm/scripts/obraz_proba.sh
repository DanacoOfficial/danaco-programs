#!/bin/bash
# skill: ocr-vlm
# danaco-id: danaco-id-0422
# program: ocr-vlm
# plik: scripts/obraz_proba.sh
#
# Obraz PNG z tekstem do prób OCR: druk (DejaVu Sans) albo pismo odręczne (krój Caveat, polskie znaki).
# Użycie: obraz_proba.sh WYNIK.png druk|reka "wiersz 1" ["wiersz 2" …]
# Rozmiar 120 x 40 mm przy 200 dpi; rendering weasyprint i pdftoppm.
set -euo pipefail
wynik=$1; styl=$2; shift 2
kroj=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/caveat/Caveat%5Bwght%5D.ttf
rodzina='"DejaVu Sans"'; [ "$styl" = reka ] && rodzina=Reka
tmp=$(mktemp -d "${TMPDIR:-/tmp}/obraz.XXXXXX")
trap 'rm -r "$tmp" >/dev/null 2>&1 || true' EXIT
{
  printf '<html><head><meta charset="utf-8"><style>@font-face{font-family:Reka;src:url("file://%s")}' "$kroj"
  printf '@page{size:120mm 40mm;margin:4mm}body{font-family:%s;font-size:%s}p{margin:0 0 2mm}</style></head><body>' "$rodzina" "$([ "$styl" = reka ] && echo 20pt || echo 13pt)"
  for wiersz in "$@"; do printf '<p>%s</p>' "$wiersz"; done
  printf '</body></html>'
} > "$tmp/o.html"
weasyprint "$tmp/o.html" "$tmp/o.pdf" 2>/dev/null
pdftoppm -r 200 -png -singlefile -f 1 -l 1 "$tmp/o.pdf" "$tmp/o"
mv "$tmp/o.png" "$wynik"
echo "obraz: $wynik ($styl, $# wiersze)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocr-vlm` · danaco-id-0422 · plik `scripts/obraz_proba.sh`
