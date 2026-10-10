#!/usr/bin/env bash
# skill: pycaps
# danaco-id: danaco-id-1153
# program: pycaps
# plik: scripts/napisy.sh
# Wypala napisy pycaps z kontrolą wyniku: niski priorytet, limit czasu, sprawdzenie, że plik powstał i trwa tyle co film.
# pycaps kończy się kodem 0 także wtedy, gdy część kroków zgłosiła błąd, więc wynik oceniamy po pliku.
# Użycie: napisy.sh FILM WYNIK SZABLON [opcje pycaps render, np. --subtitle-data plik.json --lang pl]
# Bez --subtitle-data i --transcript pycaps transkrybuje Whisperem (pierwsze wywołanie ok. 80 s, ładowanie modelu).
set -uo pipefail
[ $# -ge 3 ] || { echo "użycie: napisy.sh FILM WYNIK SZABLON [opcje]" >&2; exit 2; }
film=$1; wynik=$2; szablon=$3; shift 3
[ -f "$film" ] || { echo "brak pliku wejściowego: $film" >&2; exit 2; }
dziennik=$(mktemp "${TMPDIR:-/tmp}/pycaps.XXXXXX")
trap 'rm -f "$dziennik"' EXIT
OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 nice -n 10 timeout "${LIMIT_PYCAPS:-1800}" \
  pycaps render --input "$film" --output "$wynik" --template "$szablon" "$@" >"$dziennik" 2>&1
kod=$?
if [ $kod -ne 0 ] || [ ! -s "$wynik" ] || grep -qE 'Traceback|RuntimeError' "$dziennik"; then
  echo "render nie powiódł się (kod $kod); koniec dziennika:" >&2
  tail -12 "$dziennik" >&2
  exit 1
fi
d_we=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$film")
d_wy=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$wynik")
roznica=$(python3 -c "print(abs($d_we - $d_wy))")
echo "wynik: $wynik, czas filmu $d_we s, wyniku $d_wy s, różnica $roznica s"
python3 -c "import sys; sys.exit(0 if $roznica <= 0.2 else 1)" || { echo "długość wyniku różni się od wejścia" >&2; exit 1; }
grep -h 'Total pipeline' "$dziennik" | sed 's/^\[[0-9:]*\] //'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pycaps` · danaco-id-1153 · plik `scripts/napisy.sh`
