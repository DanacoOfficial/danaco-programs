#!/usr/bin/env bash
# skill: python-awatar-sadtalker
# danaco-id: danaco-id-1161
# program: python-awatar-sadtalker
# plik: scripts/sadtalker.sh
# Mówiąca głowa ze zdjęcia i nagrania (SadTalker, CPU) w katalogu roboczym z dowiązaniami do programu.
# Użycie: sadtalker.sh ZDJĘCIE NAGRANIE.wav WYNIK.mp4 [opcje programu, np. --pose_style 3]   (zmienne: ROZMIAR=256, LIMIT_S=1800)
set -euo pipefail
[ $# -ge 3 ] || { echo "użycie: sadtalker.sh ZDJĘCIE NAGRANIE WYNIK.mp4 [opcje]" >&2; exit 2; }
zrodlo=$(realpath -m "$1"); dzwiek=$(realpath -m "$2"); wynik=$(realpath -m "$3")
[ -s "$zrodlo" ] && [ -s "$dzwiek" ] || { echo "brak pliku wejściowego" >&2; exit 2; }
program=/danaco-nexus/danaco-programs/video/awatary/sadtalker/program
mkdir -p "$(dirname "$wynik")"
praca=$(mktemp -d "${TMPDIR:-/tmp}/sadtalker-XXXXXX")
trap 'rm -rf "$praca"' EXIT
cd "$praca"
for d in checkpoints src gfpgan; do ln -s "$program/$d" "$d"; done
nice -n 10 timeout "${LIMIT_S:-1800}" python-awatar-sadtalker "$program/inference.py" --cpu \
  --driven_audio "$dzwiek" --source_image "$zrodlo" --result_dir "$praca/wyniki" \
  --size "${ROZMIAR:-256}" --preprocess crop "${@:4}"
gotowy=$(ls -t "$praca"/wyniki/*.mp4 | head -1)
cp "$gotowy" "$wynik"
echo "wynik: $wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-sadtalker` · danaco-id-1161 · plik `scripts/sadtalker.sh`
