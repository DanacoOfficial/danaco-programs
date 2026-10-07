#!/usr/bin/env bash
set -euo pipefail
mapfile -d '' -t tab < <(find pliki -type f -print0)
echo "liczba plikow: ${#tab[@]}"
printf 'el: [%s]\n' "${tab[@]}"
