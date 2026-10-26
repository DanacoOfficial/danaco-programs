#!/usr/bin/env bash
# skill: scena-wideo
# danaco-id: danaco-id-1168
# program: scena-wideo
# plik: scripts/scena.sh
# Renderuje scenę three.js do MP4 przez scena-wideo i sprawdza wynik (plik, wymiary, pętla).
# Użycie: scena.sh SCENA KATALOG [PARAMETRY_JSON]
#   SCENA: torus | czastki | fale (gotowe sceny paczki z assets/) albo ścieżka do własnego pliku .html
#          (obok własnego pliku muszą leżeć nagranie.js i ewentualne zasoby; assets/nagranie.js skopiuj sam)
#   PARAMETRY_JSON: np. '{"sekundy":6,"fps":30,"szerokosc":1920,"wysokosc":1080,"kolor":"#ff7a1a"}'
# Zmienne: LIMIT_S (domyślnie 600), PETLA=0 pomija kontrolę zapętlenia.
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: scena.sh SCENA KATALOG [JSON]" >&2; exit 2; }
SKILL_DIR=${SKILL_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}
scena=$1; wyjscie=$2; json=${3:-"{}"}
praca=$(mktemp -d); trap 'rm -rf "$praca"' EXIT
case "$scena" in
  torus|czastki|fale) cp "$SKILL_DIR"/assets/nagranie.js "$SKILL_DIR/assets/scena-$scena.html" "$praca/"; html="$praca/scena-$scena.html" ;;
  *.html) [ -f "$scena" ] || { echo "brak pliku sceny: $scena" >&2; exit 2; }; html=$scena ;;
  *) echo "nieznana scena '$scena'; użyj torus, czastki, fale albo pliku .html" >&2; exit 2 ;;
esac
export LP_NUM_THREADS=${LP_NUM_THREADS:-4}
env -u DISPLAY nice -n 10 timeout "${LIMIT_S:-600}" scena-wideo "$html" -o "$wyjscie" -p "$json" --limit "${LIMIT_S:-600}" 2>"$praca/blad.log" \
  | tail -1 || { cat "$praca/blad.log" >&2; echo "scena-wideo zakończył się błędem albo przekroczył limit ${LIMIT_S:-600} s" >&2; exit 1; }
film=$(ls "$wyjscie"/scena.mp4 "$wyjscie"/scena.webm 2>/dev/null | head -1 || true)
[ -n "$film" ] && [ -s "$film" ] || { echo "scena-wideo nie utworzył filmu" >&2; cat "$praca/blad.log" >&2; exit 1; }
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,width,height,nb_read_frames -of csv=p=0 "$film"
if [ "${PETLA:-1}" != 0 ]; then
  bash "$SKILL_DIR/scripts/kontrola-petli.sh" "$film" | tail -1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scena-wideo` · danaco-id-1168 · plik `scripts/scena.sh`
