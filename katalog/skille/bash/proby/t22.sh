#!/usr/bin/env bash
set -euo pipefail
tab=()
echo "pusta tablica, dlugosc: ${#tab[@]}"
for x in "${tab[@]:-}"; do echo "el: $x"; done
echo "koniec bez bledu unbound"
