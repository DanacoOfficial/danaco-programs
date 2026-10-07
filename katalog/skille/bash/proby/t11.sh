#!/usr/bin/env bash
set -euo pipefail
blokada=/tmp/test-flock-$$.lock
(
  flock -n 9 || { echo "zajete, wychodze"; exit 1; }
  echo "mam blokade"
) 9>"$blokada"
