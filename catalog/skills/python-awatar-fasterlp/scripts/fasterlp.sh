#!/usr/bin/env bash
# skill: python-awatar-fasterlp
# danaco-id: danaco-id-1157
# program: python-awatar-fasterlp
# plik: scripts/fasterlp.sh
# Animuje zdjęcie ruchem z nagrania wzorcowego (FasterLivePortrait, ONNX, CPU) w katalogu roboczym z dowiązaniami.
# Użycie: fasterlp.sh ZDJĘCIE WZORZEC.mp4|.pkl KATALOG_WYNIKÓW   (zmienna LIMIT_S, domyślnie 1800)
# Wynik: KATALOG/<zdjęcie>-<wzorzec>-org.mp4 (pełny kadr), -crop.mp4 (wzorzec i wynik obok siebie), <wzorzec>.pkl (szablon ruchu).
set -euo pipefail
[ $# -eq 3 ] || { echo "użycie: fasterlp.sh ZDJĘCIE WZORZEC KATALOG" >&2; exit 2; }
zrodlo=$(realpath -m "$1"); wzorzec=$(realpath -m "$2"); katalog=$(realpath -m "$3")
[ -s "$zrodlo" ] && [ -s "$wzorzec" ] || { echo "brak pliku wejściowego" >&2; exit 2; }
skrypt=$(dirname "$(realpath "${BASH_SOURCE[0]}")")
program=/danaco-nexus/danaco-programs/video/awatary/fasterliveportrait/program
mkdir -p "$katalog"
praca=$(mktemp -d "${TMPDIR:-/tmp}/fasterlp-XXXXXX")
trap 'rm -rf "$praca"' EXIT
cd "$praca"
ln -s "$program/checkpoints" "$program/configs" "$program/assets" .
nice -n 10 timeout "${LIMIT_S:-1800}" python-awatar-fasterlp "$skrypt/uruchom-cpu.py" \
  --src_image "$zrodlo" --dri_video "$wzorzec" --cfg configs/onnx_infer.yaml --paste_back
cp -r results/*/. "$katalog"/
ls -1 "$katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-fasterlp` · danaco-id-1157 · plik `scripts/fasterlp.sh`
