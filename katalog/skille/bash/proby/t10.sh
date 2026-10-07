#!/usr/bin/env bash
set -euo pipefail
czas0=$(date +%s.%N)
seq 1 6 | xargs -P 3 -I{} bash -c 'sleep 0.3; echo "zadanie {} gotowe"'
czas1=$(date +%s.%N)
echo "czas: $(echo "$czas1 - $czas0" | bc)"
