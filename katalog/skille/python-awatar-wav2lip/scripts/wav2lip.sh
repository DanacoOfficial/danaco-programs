#!/usr/bin/env bash
# skill: python-awatar-wav2lip
# danaco-id: danaco-id-1162
# program: python-awatar-wav2lip
# plik: scripts/wav2lip.sh
# Synchronizuje usta na filmie albo zdjęciu z nagraniem (Wav2Lip, CPU) w katalogu roboczym z podkatalogiem temp.
# Użycie: wav2lip.sh TWARZ(film|zdjęcie) NAGRANIE.wav WYNIK.mp4   (zmienna LIMIT_S, domyślnie 1800)
set -euo pipefail
[ $# -eq 3 ] || { echo "użycie: wav2lip.sh TWARZ NAGRANIE WYNIK.mp4" >&2; exit 2; }
twarz=$(realpath -m "$1"); dzwiek=$(realpath -m "$2"); wynik=$(realpath -m "$3")
[ -s "$twarz" ] && [ -s "$dzwiek" ] || { echo "brak pliku wejściowego" >&2; exit 2; }
mkdir -p "$(dirname "$wynik")"
praca=$(mktemp -d "${TMPDIR:-/tmp}/wav2lip-XXXXXX")
trap 'rm -rf "$praca"' EXIT
cd "$praca"
mkdir temp
nice -n 10 timeout "${LIMIT_S:-1800}" python-awatar-wav2lip \
  /danaco-nexus/danaco-programs/wideo/awatary/wav2lip/program/inference.py \
  --checkpoint_path /danaco-nexus/danaco-programs/modele/wideo/wav2lip/wav2lip_gan.pth \
  --face "$twarz" --audio "$dzwiek" --outfile "$wynik" --nosmooth
echo "wynik: $wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-wav2lip` · danaco-id-1162 · plik `scripts/wav2lip.sh`
