#!/bin/sh
# skill: unpaper
# danaco-id: danaco-id-1268
# program: unpaper
# plik: scripts/czysc-skan.sh
#
# Czyści skan przez unpaper i zwraca zwykłe PNG: PDF jest renderowany pdftoppm do szarości w 300 DPI,
# obrazy (PNG, JPEG, TIFF, PGM) są brane wprost. unpaper zapisuje wyłącznie PNM, więc wynik konwertuje magick.
# Zmienne: DEWIACJA (maksymalny skos w stopniach, domyślnie 3.5), DPI (domyślnie 300).
# Użycie: czysc-skan.sh PLIK KATALOG_WYNIKOW [dodatkowe opcje unpaper]

if [ "$#" -lt 2 ]; then
  echo "Użycie: czysc-skan.sh PLIK KATALOG_WYNIKOW [opcje unpaper]" >&2
  exit 64
fi

plik=$1
katalog=$2
shift 2

dewiacja=${DEWIACJA:-3.5}
dpi=${DPI:-300}

mkdir -p "$katalog" || exit 1
robocze=$(mktemp -d "${TMPDIR:-/tmp}/czysc-skan.XXXXXX") || exit 1
trap 'rm -rf "$robocze"' EXIT

case "$plik" in
  *.pdf | *.PDF)
    pdftoppm -r "$dpi" -gray "$plik" "$robocze/strona" || exit $?
    ;;
  *)
    cp "$plik" "$robocze/strona-1.${plik##*.}" || exit 1
    ;;
esac

for wejscie in "$robocze"/strona-*; do
  nazwa=$(basename "${wejscie%.*}")
  unpaper --overwrite --dpi "$dpi" -dv "$dewiacja" "$@" "$wejscie" "$robocze/$nazwa-czysty.pgm" >&2 || exit $?
  magick "$robocze/$nazwa-czysty.pgm" "$katalog/$nazwa.png" || exit $?
  echo "$katalog/$nazwa.png"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `unpaper` · danaco-id-1268 · plik `scripts/czysc-skan.sh`
