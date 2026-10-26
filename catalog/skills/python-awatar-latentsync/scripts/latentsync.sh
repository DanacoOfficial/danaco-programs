#!/usr/bin/env bash
# skill: python-awatar-latentsync
# danaco-id: danaco-id-1158
# program: python-awatar-latentsync
# plik: scripts/latentsync.sh
# Uruchamia LatentSync we własnym katalogu roboczym z dowiązaniami do programu (katalog programu jest tylko do odczytu).
# Użycie: latentsync.sh FILM.mp4 GŁOS.wav WYNIK.mp4   (zmienne: KROKI=5, LIMIT_S=3600)
set -euo pipefail
[ $# -eq 3 ] || { echo "użycie: latentsync.sh FILM GŁOS WYNIK.mp4" >&2; exit 2; }
film=$(realpath -m "$1"); glos=$(realpath -m "$2"); wynik=$(realpath -m "$3")
[ -s "$film" ] && [ -s "$glos" ] || { echo "brak pliku wejściowego" >&2; exit 2; }
program=/danaco-nexus/danaco-programs/video/awatary/latentsync/program
mkdir -p "$(dirname "$wynik")"
praca=$(mktemp -d "${TMPDIR:-/tmp}/latentsync-XXXXXX")
trap 'rm -rf "$praca"' EXIT
cd "$praca"
cp -rs "$program"/. .
nice -n 10 timeout "${LIMIT_S:-3600}" python-awatar-latentsync -m scripts.inference \
  --unet_config_path configs/unet/stage2_512.yaml \
  --inference_ckpt_path checkpoints/latentsync_unet.pt \
  --inference_steps "${KROKI:-5}" --guidance_scale 1.0 --enable_deepcache \
  --video_path "$film" --audio_path "$glos" --video_out_path "$wynik"
echo "wynik: $wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-latentsync` · danaco-id-1158 · plik `scripts/latentsync.sh`
