#!/usr/bin/env bash
# skill: wasmtime
# danaco-id: danaco-id-0912
# program: wasmtime
# plik: scripts/uruchom-z-limitami.sh
# Uruchamia moduł WASI z paliwem, czasem i pamięcią; wejście z pliku lub puste.
# Użycie: uruchom-z-limitami.sh moduł.wasm [wejście.txt] [-- argumenty modułu]
# Zmienne: PALIWO (domyślnie 2000000000), CZAS (60s), PAMIEC w bajtach (268435456).
# Kod wyjścia: kod modułu; 124 gdy przekroczono limit czasu lub paliwa; 2 błąd użycia.
set -uo pipefail

if [ "$#" -lt 1 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: podaj plik .wasm jako pierwszy argument" >&2
  exit 2
fi

modul=$1
shift
wejscie=/dev/null
if [ "$#" -gt 0 ] && [ "$1" != "--" ]; then
  wejscie=$1
  shift
fi
[ "${1:-}" = "--" ] && shift

paliwo=${PALIWO:-2000000000}
czas=${CZAS:-60s}
pamiec=${PAMIEC:-268435456}

wasmtime run -W "fuel=$paliwo" -W "timeout=$czas" -W "max-memory-size=$pamiec" \
  "$modul" "$@" < "$wejscie" 2> "${TMPDIR:-/tmp}/wasmtime-blad.$$"
kod=$?

if grep -qE 'all fuel consumed|trap: interrupt' "${TMPDIR:-/tmp}/wasmtime-blad.$$"; then
  echo "PRZEKROCZONO LIMIT: $(grep -oE 'all fuel consumed|trap: interrupt' "${TMPDIR:-/tmp}/wasmtime-blad.$$" | head -1)" >&2
  kod=124
elif [ "$kod" -ne 0 ]; then
  head -5 "${TMPDIR:-/tmp}/wasmtime-blad.$$" >&2
fi
/danaco-nexus/danaco-programs/bin/rm -f "${TMPDIR:-/tmp}/wasmtime-blad.$$"
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wasmtime` · danaco-id-0912 · plik `scripts/uruchom-z-limitami.sh`
