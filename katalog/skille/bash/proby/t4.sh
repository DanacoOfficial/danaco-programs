#!/usr/bin/env bash
set -euo pipefail
# ZLA wersja (rozbija sie na spacjach) - tylko do pokazania w skillu, nie uruchamiamy petlą for
echo "-- for bez cudzyslowu (pulapka, NIE tak) --"
for f in $(ls pliki); do echo "zle: [$f]"; done | head -6

echo "-- find -print0 + while read -d '' (poprawnie) --"
while IFS= read -r -d '' f; do
  echo "ok: [$f]"
done < <(find pliki -type f -print0)
