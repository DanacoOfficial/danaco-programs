#!/usr/bin/env bash
# skill: wasm-objdump
# danaco-id: danaco-id-0910
# program: wasm-objdump
# plik: scripts/podsumowanie-modulu.sh
# Raport o module WASM: rozmiar, sekcje, eksporty, importy i wskazanie hosta.
# Użycie: podsumowanie-modulu.sh plik.wasm
# Kod wyjścia: 0 moduł poprawny, 1 moduł niepoprawny, 2 błąd użycia.
set -euo pipefail

if [ "$#" -ne 1 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: podaj jeden plik .wasm" >&2
  exit 2
fi

modul=$1
if ! wasm-validate "$modul" 2> /dev/null; then
  echo "BŁĄD: $modul nie jest poprawnym modułem (rozszerzenia: dodaj --enable-… do wasm-validate)" >&2
  exit 1
fi

echo "plik: $modul ($(stat -c %s "$modul") B)"
echo "-- sekcje:"
wasm-objdump -h "$modul" | awk '/start=/ { print "  " $1 " " $NF }'

echo "-- eksporty:"
wasm-objdump -x -j Export "$modul" | awk '/ -> / { print "  " $0 }'

importy=$(wasm-objdump -x -j Import "$modul" | awk '/<-/ { print $NF }' || true)
echo "-- importy:"
if [ -z "$importy" ]; then
  echo "  brak (moduł niezależny od hosta)"
else
  printf '%s\n' "$importy" | sed 's/^/  /'
fi

if printf '%s\n' "$importy" | grep -q '^env\.'; then
  echo "host: JavaScript (plik .js z emcc); wasmtime odmówi startu (unknown import)"
elif printf '%s\n' "$importy" | grep -q '^wasi_snapshot_preview1\.'; then
  echo "host: WASI, uruchom wasmtime run"
else
  echo "host: dowolny, moduł nie importuje funkcji systemowych"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wasm-objdump` · danaco-id-0910 · plik `scripts/podsumowanie-modulu.sh`
