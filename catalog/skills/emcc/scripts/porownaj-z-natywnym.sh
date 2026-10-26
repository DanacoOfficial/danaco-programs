#!/usr/bin/env bash
# skill: emcc
# danaco-id: danaco-id-0700
# program: emcc
# plik: scripts/porownaj-z-natywnym.sh
# Kompiluje program C natywnie (cc) i do WASI (emcc), uruchamia oba na tych samych argumentach
# i porównuje standardowe wyjście. Użycie: porownaj-z-natywnym.sh plik.c [argumenty programu...]
# Kod wyjścia: 0 wyniki identyczne, 1 różnica, 2 błąd użycia lub budowy.
set -euo pipefail

if [ "$#" -lt 1 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: podaj plik źródłowy C jako pierwszy argument" >&2
  exit 2
fi

zrodlo=$1
shift
katalog=$(mktemp -d "${TMPDIR:-/tmp}/porownanie-wasm.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -rf "$katalog"' EXIT

cc -O2 -o "$katalog/natywny" "$zrodlo" || { echo "BŁĄD: kompilacja natywna nie powiodła się" >&2; exit 2; }
emcc -O2 -sSTANDALONE_WASM -o "$katalog/modul.wasm" "$zrodlo" 2> "$katalog/emcc.log" \
  || { cat "$katalog/emcc.log" >&2; echo "BŁĄD: emcc nie zbudował modułu" >&2; exit 2; }

"$katalog/natywny" "$@" > "$katalog/natywny.txt" || true
wasmtime run "$katalog/modul.wasm" "$@" > "$katalog/wasm.txt" 2> /dev/null || true

if diff -u "$katalog/natywny.txt" "$katalog/wasm.txt"; then
  echo "zgodne: wynik WASM identyczny z natywnym"
  exit 0
fi
echo "RÓŻNICA: sprawdź rozmiary typów (long, size_t) i niezdefiniowane zachowania" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `emcc` · danaco-id-0700 · plik `scripts/porownaj-z-natywnym.sh`
