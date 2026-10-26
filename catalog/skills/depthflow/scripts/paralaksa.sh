#!/usr/bin/env bash
# skill: depthflow
# danaco-id: danaco-id-1128
# program: depthflow
# plik: scripts/paralaksa.sh
# Zdjęcie -> mapa głębi 16 bit -> paralaksa z ruchem -> kontrola ruchu.
# Użycie: paralaksa.sh ZDJĘCIE RUCH SIŁA WYNIK.mp4 [SEKUNDY=6] [SZEROKOŚĆ=1920] [WYSOKOŚĆ=1080] [KLATKI=30]
# Pętla (poziomo, pionowo, okrag, orbita, dolly) jest sprawdzana pod kątem szwu.
set -euo pipefail
[ $# -ge 4 ] || { echo "użycie: paralaksa.sh ZDJĘCIE RUCH SIŁA WYNIK.mp4 [SEKUNDY] [SZER] [WYS] [KLATKI]" >&2; exit 2; }
foto=$1; ruch=$2; sila=$3; wynik=$4; sek=${5:-6}; szer=${6:-1920}; wys=${7:-1080}; kl=${8:-30}
[ -f "$foto" ] || { echo "brak pliku wejściowego: $foto" >&2; exit 2; }
SKILL_DIR=${SKILL_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}
PY=/danaco-nexus/danaco-programs/video/depthflow/srodowisko/bin/python
praca=$(mktemp -d); trap 'rm -rf "$praca"' EXIT
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4} MKL_NUM_THREADS=${MKL_NUM_THREADS:-4} OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-4}
nice -n 10 glebia "$foto" --16bit -o "$praca/glebia.png" >/dev/null
env -u DISPLAY WINDOW_BACKEND=headless HF_HUB_OFFLINE=1 nice -n 10 timeout 3600 \
  "$PY" "$SKILL_DIR/scripts/ruch-paralaksy.py" "$ruch" "$sila" \
  input -i "$foto" -d "$praca/glebia.png" main -o "$wynik" -w "$szer" -h "$wys" -t "$sek" -f "$kl" >"$praca/render.log" 2>&1 \
  || { tail -5 "$praca/render.log" >&2; exit 1; }
[ -s "$wynik" ] || { echo "render nie utworzył pliku $wynik" >&2; exit 1; }
opcja=""
case "$ruch" in najazd|odjazd) ;; *) opcja="--petla" ;; esac
"$PY" "$SKILL_DIR/scripts/kontrola-ruchu.py" "$wynik" $opcja

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `depthflow` · danaco-id-1128 · plik `scripts/paralaksa.sh`
