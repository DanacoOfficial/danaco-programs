#!/bin/bash
# skill: kraken
# danaco-id: danaco-id-0409
# program: kraken
# plik: scripts/wiersz_proba.sh
#
# Obraz PNG (8 bitów, skala szarości, 150 dpi) z wierszami tekstu krojem Liberation Serif do prób OCR.
# Użycie: wiersz_proba.sh WYNIK.png "wiersz 1" ["wiersz 2" …]
#   ROZMIAR="160mm 60mm" — rozmiar strony (domyślnie 120mm 18mm, czyli jeden wiersz 709 x 107 px)
set -euo pipefail
wynik=$1; shift
tmp=$(mktemp -d "${TMPDIR:-/tmp}/wiersz.XXXXXX")
trap 'rm -r "$tmp" >/dev/null 2>&1 || true' EXIT
{
  printf '<html><head><meta charset="utf-8"><style>@page{size:%s;margin:6mm}' "${ROZMIAR:-120mm 18mm}"
  printf 'body{font:16pt "Liberation Serif",serif}p{margin:0 0 4mm}</style></head><body>'
  for wiersz in "$@"; do printf '<p>%s</p>' "$wiersz"; done
  printf '</body></html>'
} > "$tmp/w.html"
weasyprint "$tmp/w.html" "$tmp/w.pdf" 2>/dev/null
pdftoppm -r 150 -gray -png -singlefile "$tmp/w.pdf" "$tmp/w"
mv "$tmp/w.png" "$wynik"
echo "obraz: $wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kraken` · danaco-id-0409 · plik `scripts/wiersz_proba.sh`
