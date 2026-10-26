#!/bin/bash
# skill: ocrmypdf
# danaco-id: danaco-id-0423
# program: ocrmypdf
# plik: scripts/skan_proba.sh
#
# Obraz PNG udający skan strony A4 (200 dpi, skala szarości, bez warstwy tekstu) do prób OCR.
# Użycie: skan_proba.sh WYNIK.png "wiersz 1" ["wiersz 2" …]
#   OBROT=90 skan_proba.sh …   tekst obrócony o podany kąt (próba --rotate-pages)
# Rendering: weasyprint (HTML -> PDF) i pdftoppm (PDF -> PNG).
set -euo pipefail
wynik=$1; shift
tmp=$(mktemp -d "${TMPDIR:-/tmp}/skan.XXXXXX")
trap 'rm -r "$tmp" >/dev/null 2>&1 || true' EXIT
{
  printf '<html><head><meta charset="utf-8"><style>@page{size:A4;margin:25mm}'
  printf 'body{font:14pt "DejaVu Sans",sans-serif}div{transform:rotate(%sdeg);transform-origin:center 40%%;margin-top:40mm}</style></head><body><div>' "${OBROT:-0}"
  for wiersz in "$@"; do printf '<p>%s</p>' "$wiersz"; done
  printf '</div></body></html>'
} > "$tmp/s.html"
weasyprint "$tmp/s.html" "$tmp/s.pdf" 2>/dev/null
pdftoppm -r 200 -gray -png -singlefile -f 1 -l 1 "$tmp/s.pdf" "$tmp/s"
mv "$tmp/s.png" "$wynik"
echo "skan: $wynik (200 dpi, $(($#)) wiersze, obrót ${OBROT:-0}°)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocrmypdf` · danaco-id-0423 · plik `scripts/skan_proba.sh`
