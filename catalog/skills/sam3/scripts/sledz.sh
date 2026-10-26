#!/usr/bin/env bash
# skill: sam3
# danaco-id: danaco-id-1167
# program: sam3
# plik: scripts/sledz.sh
# Śledzenie obiektu na filmie (sam3, CPU) z ustawieniami serwera współdzielonego i kontrolą wyniku: liczba masek,
# kod wyjścia 2 (brak obiektu na klatce 0). Czas klatki to 1,3 do 3,4 s niezależnie od rozdzielczości,
# więc skrypt podaje budżet, a zaczynanie od FRAMES=5 jest zalecane.
# Użycie: sledz.sh FILM KATALOG_MASEK X,Y [edgetam|sam2] [OPCJE sam3, np. --neg 10,10 --overlay podglad.mp4]
# Zmienne: FRAMES (domyślnie wszystkie klatki), WATKI (domyślnie 4), LIMIT_SAM3 (sekundy, domyślnie 7200).
set -uo pipefail
[ $# -ge 3 ] || { echo "użycie: sledz.sh FILM KATALOG X,Y [edgetam|sam2] [opcje]" >&2; exit 2; }
film=$1; katalog=$2; punkt=$3; model=${4:-edgetam}
shift 3; [ $# -gt 0 ] && shift
[ -f "$film" ] || { echo "brak pliku wejściowego: $film" >&2; exit 2; }
M=/danaco-nexus/danaco-programs/models/wideo/sam3
case "$model" in
  edgetam) plik=$M/edgetam_f16.ggml ;;
  sam2) plik=$M/sam2.1_hiera_tiny_f16.ggml ;;
  *) echo "model: edgetam albo sam2" >&2; exit 2 ;;
esac
opcje=(--model "$plik" --video "$film" --out "$katalog" --point "$punkt" --threads "${WATKI:-4}")
[ -n "${FRAMES:-}" ] && opcje+=(--frames "$FRAMES")
dziennik=$(mktemp "${TMPDIR:-/tmp}/sam3.XXXXXX")
trap 'rm -f "$dziennik"' EXIT
nice -n 10 timeout "${LIMIT_SAM3:-7200}" sam3 "${opcje[@]}" "$@" >"$dziennik" 2>&1
kod=$?
if [ $kod -eq 2 ]; then
  echo "sam3 nie dodał obiektu na klatce 0 (kod 2): zmień punkt, dodaj --box albo użyj modelu sam2" >&2; exit 2
elif [ $kod -ne 0 ]; then
  echo "sam3 nie powiódł się (kod $kod):" >&2; tail -8 "$dziennik" >&2; exit 1
fi
grep -E 'frames in|masks' "$dziennik"
echo "maski: $(ls "$katalog"/*.png | wc -l)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sam3` · danaco-id-1167 · plik `scripts/sledz.sh`
