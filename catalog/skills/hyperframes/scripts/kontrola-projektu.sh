#!/usr/bin/env bash
# skill: hyperframes
# danaco-id: danaco-id-1139
# program: hyperframes
# plik: scripts/kontrola-projektu.sh
# Kontrola przed renderem na serwerze: zasoby z sieci w projekcie, lint i pełna kontrola (check).
# Lint nie zgłasza skryptów i czcionek z sieci, a render bez sieci wtedy pada, więc kontrola sieci
# jest osobnym krokiem. Użycie: kontrola-projektu.sh PROJEKT   (kod 0 = można renderować)
set -uo pipefail
[ $# -eq 1 ] || { echo "użycie: kontrola-projektu.sh PROJEKT" >&2; exit 2; }
projekt=$1
[ -f "$projekt/index.html" ] || { echo "brak pliku index.html w projekcie $projekt" >&2; exit 2; }
blad=0

siec=$(grep -rnE --include='*.html' --include='*.css' --include='*.js' \
  "(src|href)=[\"']https?://|url\(['\"]?https?://|@import[^;]*https?://" \
  "$projekt" --exclude-dir=node_modules --exclude-dir=renders --exclude-dir=snapshots || true)
if [ -n "$siec" ]; then
  echo "zasoby z sieci (render bez sieci nie zadziała, skopiuj je do projektu):"
  echo "$siec"
  blad=1
else
  echo "zasoby z sieci: brak"
fi

raport=$(mktemp "${TMPDIR:-/tmp}/hf-check.XXXXXX")
trap 'rm -f "$raport"' EXIT
OMP_NUM_THREADS=4 nice -n 10 timeout 300 hyperframes check "$projekt" >"$raport" 2>&1
kod=$?
sed 's/\x1b\[[0-9;]*m//g' "$raport" | grep -E 'error\(s\)|errors,|text checks|issues across|Check (passed|failed)' | head -12
if [ $kod -ne 0 ]; then
  echo "check: wykryto błędy (kod $kod)"
  sed 's/\x1b\[[0-9;]*m//g' "$raport" | grep -iE '✗|error' | head -15
  blad=1
fi
[ $blad -eq 0 ] && echo "kontrola projektu: zgodny"
exit $blad

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hyperframes` · danaco-id-1139 · plik `scripts/kontrola-projektu.sh`
