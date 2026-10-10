#!/usr/bin/env bash
# skill: python-awatar-liveportrait
# danaco-id: danaco-id-1159
# program: python-awatar-liveportrait
# plik: scripts/liveportrait.sh
# Przenosi mimikę i ruch głowy z nagrania wzorcowego na zdjęcie (LivePortrait, CPU).
# Użycie: liveportrait.sh ZDJĘCIE WZORZEC.mp4|.pkl KATALOG_WYNIKÓW   (zmienna LIMIT_S, domyślnie 1800)
# Wynik: KATALOG/<zdjęcie>--<wzorzec>.mp4 (kadr pełny) i ..._concat.mp4 (źródło, wzorzec i wynik obok siebie).
set -euo pipefail
[ $# -eq 3 ] || { echo "użycie: liveportrait.sh ZDJĘCIE WZORZEC KATALOG" >&2; exit 2; }
zrodlo=$(realpath -m "$1"); wzorzec=$(realpath -m "$2"); katalog=$(realpath -m "$3")
[ -s "$zrodlo" ] && [ -s "$wzorzec" ] || { echo "brak pliku wejściowego" >&2; exit 2; }
mkdir -p "$katalog"
nice -n 10 timeout "${LIMIT_S:-1800}" python-awatar-liveportrait \
  /danaco-nexus/danaco-programs/wideo/awatary/liveportrait/program/inference.py \
  -s "$zrodlo" -d "$wzorzec" -o "$katalog" --flag-force-cpu --no-flag-use-half-precision
ls -1 "$katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-liveportrait` · danaco-id-1159 · plik `scripts/liveportrait.sh`
