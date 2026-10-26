#!/usr/bin/env bash
# skill: python-wideo
# danaco-id: danaco-id-1164
# program: python-wideo
# plik: scripts/rvm.sh
# Usuwanie tła z filmu z osobą (RobustVideoMatting, mobilenetv3) na CPU, bez zielonego ekranu.
# Wynik: KATALOG/alfa.mp4 (maska w odcieniach szarości), KATALOG/kompozycja.mp4 (osoba na zielonym tle
# RGB 120,255,155) albo, przy trybie png, sekwencje KATALOG/alfa/*.png i KATALOG/kompozycja/*.png.
# Przezroczystość daje wyłącznie maska alfa; film MP4 nie ma kanału alfa.
# Użycie: rvm.sh FILM KATALOG [video|png]
# Czas na CPU: ok. 0,7 s na klatkę 320x180 na obciążonym serwerze; długi materiał najpierw na wycinku.
set -uo pipefail
[ $# -ge 2 ] || { echo "użycie: rvm.sh FILM KATALOG [video|png]" >&2; exit 2; }
film=$1; katalog=$2; tryb=${3:-video}
[ -f "$film" ] || { echo "brak pliku wejściowego: $film" >&2; exit 2; }
mkdir -p "$katalog"
wspolne=(--variant mobilenetv3 --checkpoint /danaco-nexus/danaco-programs/models/wideo/rvm/rvm_mobilenetv3.pth
  --device cpu --input-source "$film" --disable-progress)
if [ "$tryb" = png ]; then
  opcje=("${wspolne[@]}" --output-type png_sequence --output-composition "$katalog/kompozycja" --output-alpha "$katalog/alfa")
else
  opcje=("${wspolne[@]}" --output-type video --output-composition "$katalog/kompozycja.mp4" --output-alpha "$katalog/alfa.mp4")
fi
dziennik=$(mktemp "${TMPDIR:-/tmp}/rvm.XXXXXX")
trap 'rm -f "$dziennik"' EXIT
OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 nice -n 10 timeout "${LIMIT_RVM:-3600}" \
  python-wideo /danaco-nexus/danaco-programs/video/rvm/program/inference.py "${opcje[@]}" >"$dziennik" 2>&1
kod=$?
if [ $kod -ne 0 ]; then
  echo "RVM nie powiódł się (kod $kod):" >&2
  tail -10 "$dziennik" >&2
  exit 1
fi
if [ "$tryb" = png ]; then
  echo "klatki alfa: $(ls "$katalog/alfa" | wc -l), kompozycji: $(ls "$katalog/kompozycja" | wc -l)"
else
  test -s "$katalog/alfa.mp4" -a -s "$katalog/kompozycja.mp4" || { echo "brak plików wynikowych" >&2; exit 1; }
  echo "wynik: $katalog/alfa.mp4, $katalog/kompozycja.mp4"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-wideo` · danaco-id-1164 · plik `scripts/rvm.sh`
