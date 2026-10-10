#!/usr/bin/env bash
# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/sklad.sh
# Uruchamia skrypt składu Scribusa bez ekranu: xvfb-run, ścieżka bezwzględna skryptu, katalog
# wywołania w zmiennej SKLAD_KATALOG (nakładka AppImage zmienia katalog roboczy na katalog programu),
# odfiltrowany szum Qt i czcionek oraz kod wyjścia 1 przy wyjątku w skrypcie (Scribus kończy się wtedy kodem 0).
# Użycie: sklad.sh skrypt.py [argumenty skryptu...]
set -euo pipefail
export SKLAD_BIBLIOTEKA=$(dirname "$(realpath "${BASH_SOURCE[0]}")")
[ $# -ge 1 ] || { echo "użycie: $0 skrypt.py [argumenty...]" >&2; exit 2; }
skrypt=$(realpath "$1"); shift
export SKLAD_KATALOG=$PWD
rm -f "$SKLAD_KATALOG/sklad-blad.txt"
log=$(mktemp)
trap 'rm -f "$log"' EXIT
kod=0
xvfb-run -a scribus -g -ns -py "$skrypt" "$@" > "$log" 2>&1 || kod=$?
grep -v -E 'qt\.glx|Run experimental bundle|^$|^(cff header|read INDEX|size [0-9]|INDEX ends|[0-9]+ "|parsed |new SID|writeCard|writeDict|writeReal|patch )' "$log" || true
if [ -s "$SKLAD_KATALOG/sklad-blad.txt" ]; then
  cat "$SKLAD_KATALOG/sklad-blad.txt" >&2
  exit 1
fi
if grep -q '^Traceback' "$log"; then
  echo "wyjątek w skrypcie składu" >&2
  exit 1
fi
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/sklad.sh`
