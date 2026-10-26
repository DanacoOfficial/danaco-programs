#!/usr/bin/env bash
# skill: wasm-opt
# danaco-id: danaco-id-0911
# program: wasm-opt
# plik: scripts/zysk-optymalizacji.sh
# Porównuje poziomy wasm-opt na jednym module: rozmiar surowy, po gzip i poprawność.
# Użycie: zysk-optymalizacji.sh plik.wasm
# Kod wyjścia: 0 wszystkie warianty poprawne, 1 któryś wariant niepoprawny, 2 błąd użycia.
set -euo pipefail

if [ "$#" -ne 1 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: podaj jeden plik .wasm" >&2
  exit 2
fi

modul=$1
katalog=$(mktemp -d "${TMPDIR:-/tmp}/zysk-wasm.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -rf "$katalog"' EXIT

rozmiar() { stat -c %s "$1"; }
po_gzip() { gzip -9 -c "$1" | wc -c; }

printf '%-14s %10s %10s %s\n' wariant bajty gzip stan
printf '%-14s %10s %10s %s\n' oryginal "$(rozmiar "$modul")" "$(po_gzip "$modul")" -

kod=0
for poziom in -O2 -O3 -Os -Oz; do
  wynik="$katalog/wynik$poziom.wasm"
  if ! wasm-opt "$poziom" --strip-debug "$modul" -o "$wynik" 2> "$katalog/blad.txt"; then
    printf '%-14s %10s %10s %s\n' "$poziom" - - "BŁĄD: $(head -1 "$katalog/blad.txt")"
    kod=1
    continue
  fi
  if wasm-validate "$wynik" 2> /dev/null; then
    stan=poprawny
  else
    stan=niepoprawny
    kod=1
  fi
  printf '%-14s %10s %10s %s\n' "$poziom" "$(rozmiar "$wynik")" "$(po_gzip "$wynik")" "$stan"
done
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wasm-opt` · danaco-id-0911 · plik `scripts/zysk-optymalizacji.sh`
