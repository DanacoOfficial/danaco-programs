#!/bin/bash
# skill: htop · danaco-id: danaco-id-0281 · program: htop · plik: scripts/htop-ekran.sh
# Rysuje jeden pełny ekran htop w pseudoterminalu (script), tylko do odczytu, i wypisuje go jako czysty tekst.
# Użycie: htop-ekran.sh [opcje htop, np. -u admin -t -s PERCENT_CPU -F nazwa]; KOLUMNY (domyślnie 160), WIERSZE (40).
set -euo pipefail
kolumny=${KOLUMNY:-160}
wiersze=${WIERSZE:-40}
surowy=$(mktemp)
trap 'rm -f -- "$surowy"' EXIT
opcje=$(printf '%q ' "$@")
TERM=xterm timeout 30 script -qec "stty cols $kolumny rows $wiersze; htop -n 1 -C -U -M --readonly $opcje" /dev/null > "$surowy" < /dev/null
sed 's/\x1b\[[0-9]*;[0-9]*H/\n/g; s/\x1b\[[0-9;?]*[a-zA-Z]//g; s/\x1b[()][A-Z0-9]//g; s/\x1b[=>]//g' "$surowy" \
  | tr '\r' '\n' | sed 's/[[:space:]]*$//' | grep -v '^$'
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `htop` · danaco-id-0281 · plik `scripts/htop-ekran.sh`
