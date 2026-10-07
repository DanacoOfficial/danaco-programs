#!/usr/bin/env bash
set -euo pipefail
if read -r -t 2 odp; then
  echo "odczytano: $odp"
else
  echo "brak wejscia w 2s - konczymy zamiast wisiec do limit_s"
fi
