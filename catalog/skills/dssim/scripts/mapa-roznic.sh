#!/usr/bin/env bash
# skill: dssim
# danaco-id: danaco-id-0961
# program: dssim
# plik: scripts/mapa-roznic.sh
# Zapisuje zestawienie: oryginał, wariant i mapa różnic dssim (skala 0) obok siebie w jednym pliku PNG.
# Użycie: mapa-roznic.sh ORYGINAL.png WARIANT.png ZESTAWIENIE.png
# Kod wyjścia: 0 zestawienie zapisane, 1 błąd porównania (np. różne wymiary), 2 błąd użycia.
set -uo pipefail

if [ "$#" -ne 3 ] || [ ! -f "$1" ] || [ ! -f "$2" ]; then
  echo "BŁĄD: użycie: mapa-roznic.sh ORYGINAL.png WARIANT.png ZESTAWIENIE.png" >&2
  exit 2
fi

oryginal=$1
wariant=$2
zestawienie=$3
katalog=$(mktemp -d "${TMPDIR:-/tmp}/mapa-roznic.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -rf "$katalog"' EXIT

if ! wynik=$(dssim -o "$katalog/mapa.png" "$oryginal" "$wariant" 2>&1); then
  echo "BŁĄD: $(printf '%s' "$wynik" | head -1)" >&2
  exit 1
fi
magick "$oryginal" "$wariant" "$katalog/mapa.png-0.png" +append "$zestawienie"
echo "dssim: $(printf '%s\n' "$wynik" | cut -f1)"
echo "zestawienie: $zestawienie (oryginał, wariant, mapa różnic)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dssim` · danaco-id-0961 · plik `scripts/mapa-roznic.sh`
