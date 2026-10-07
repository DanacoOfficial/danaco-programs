#!/usr/bin/env bash
set -euo pipefail
wejscie=""; wyjscie=""; verbose=0
while getopts ":i:o:v" opt; do
  case "$opt" in
    i) wejscie="$OPTARG" ;;
    o) wyjscie="$OPTARG" ;;
    v) verbose=1 ;;
    \?) echo "nieznana opcja: -$OPTARG" >&2; exit 2 ;;
    :) echo "opcja -$OPTARG wymaga argumentu" >&2; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
echo "wejscie=$wejscie wyjscie=$wyjscie verbose=$verbose reszta=$*"
