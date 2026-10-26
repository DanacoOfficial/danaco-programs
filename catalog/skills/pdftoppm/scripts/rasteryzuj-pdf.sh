#!/bin/sh
# skill: pdftoppm
# danaco-id: danaco-id-1267
# program: pdftoppm
# plik: scripts/rasteryzuj-pdf.sh
#
# Zamienia strony PDF na PNG dla wybranego celu (ocr, podglad, druk, miniatura) i pilnuje budżetu pikseli
# pojedynczej strony: gdy zadane DPI przekroczyłoby MAX_MP megapikseli (domyślnie 40), obniża je.
# Użycie: rasteryzuj-pdf.sh PLIK.pdf KATALOG [CEL]
# Pierwszy wiersz wyjścia: stron=N dpi=D cel=C [obnizono-dpi]; potem lista plików.

if [ "$#" -lt 2 ]; then
  echo "Użycie: rasteryzuj-pdf.sh PLIK.pdf KATALOG [ocr|podglad|druk|miniatura]" >&2
  exit 64
fi

plik=$1
katalog=$2
cel=${3:-podglad}
limit_mp=${MAX_MP:-40}

case "$cel" in
  ocr | druk) dpi=300 ;;
  podglad) dpi=150 ;;
  miniatura) dpi=0 ;;
  *)
    echo "Nieznany cel: $cel (dozwolone: ocr, podglad, druk, miniatura)" >&2
    exit 64
    ;;
esac

stron=$(pdfinfo "$plik" | awk '/^Pages:/ {print $2}')
rozmiar=$(pdfinfo "$plik" | awk '/^Page size:/ {print $3, $5}')
if [ -z "$stron" ] || [ -z "$rozmiar" ]; then
  echo "Nie odczytano liczby stron ani rozmiaru: $plik" >&2
  exit 1
fi

mkdir -p "$katalog"

if [ "$cel" = "miniatura" ]; then
  pdftoppm -scale-to 400 -png "$plik" "$katalog/miniatura" || exit $?
  echo "stron=$stron dpi=0 cel=$cel"
else
  nowe=$(echo "$rozmiar" | awk -v dpi="$dpi" -v limit="$limit_mp" '{
    szer = $1 / 72; wys = $2 / 72
    if (szer * wys * dpi * dpi / 1000000 > limit) printf "%d", sqrt(limit * 1000000 / (szer * wys))
    else printf "%d", dpi
  }')
  znacznik=""
  if [ "$nowe" -lt "$dpi" ]; then
    dpi=$nowe
    znacznik=" obnizono-dpi"
  fi
  pdftoppm -r "$dpi" -png "$plik" "$katalog/strona" || exit $?
  echo "stron=$stron dpi=$dpi cel=$cel$znacznik"
fi

ls -1 "$katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pdftoppm` · danaco-id-1267 · plik `scripts/rasteryzuj-pdf.sh`
