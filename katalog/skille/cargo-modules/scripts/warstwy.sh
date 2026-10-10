#!/bin/bash
# skill: cargo-modules · danaco-id: danaco-id-0657 · program: cargo-modules · plik: scripts/warstwy.sh
# Zlicza krawędzie "uses" między modułami najwyższego poziomu crate'a z grafu DOT cargo-modules.
# Użycie: warstwy.sh graf.dot   (graf z: cargo-modules dependencies --lib --no-externs --no-sysroot --no-owns)
set -euo pipefail
plik="${1:?użycie: warstwy.sh graf.dot}"
grep -- '->' "$plik" \
  | sed -E 's/^[[:space:]]*"([^"]+)" -> "([^"]+)".*/\1 \2/' \
  | awk '{ split($1, a, "::"); split($2, b, "::"); if (a[2] != "" && b[2] != "" && a[2] != b[2]) print a[2] " -> " b[2] }' \
  | sort | uniq -c
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
