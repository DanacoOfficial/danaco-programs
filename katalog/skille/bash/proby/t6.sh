#!/usr/bin/env bash
set -euo pipefail
tmp="$(mktemp -d)"
sprzatanie() { rm -rf -- "$tmp"; echo "sprzatniete: $tmp" >&2; }
trap sprzatanie EXIT
blad() { echo "BLAD w linii $1, kod $2" >&2; }
trap 'blad "$LINENO" "$?"' ERR
echo "praca w $tmp"
: > "$tmp/plik"
false
echo "nie dojdzie tu"
