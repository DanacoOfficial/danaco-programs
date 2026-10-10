#!/usr/bin/env bash
# skill: bash · danaco-id: danaco-id-0251 · program: bash · plik: scripts/getopts-wzor.sh
# Wzór skryptu z opcjami: -i PLIK (wymagana), -v (flaga), pozostałe argumenty po opcjach.
set -euo pipefail
gleboko=0
while getopts ":i:v" opt; do
  case "$opt" in
    i) wejscie=$OPTARG ;;
    v) gleboko=1 ;;
    *) echo "zla opcja: -$OPTARG" >&2; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
echo "wejscie=${wejscie:?brak -i} gleboko=$gleboko reszta=$*"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bash` · danaco-id-0251 · plik `scripts/getopts-wzor.sh`
