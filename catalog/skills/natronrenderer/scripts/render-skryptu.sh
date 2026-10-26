#!/usr/bin/env bash
# skill: natronrenderer
# danaco-id: danaco-id-1123
# program: NatronRenderer
# plik: scripts/render-skryptu.sh
# Renderuje skrypt Pythona (funkcja createInstance) w NatronRenderer na serwerze współdzielonym:
# izolowany HOME, niski priorytet, limit czasu z twardym zabiciem i kontrola dziennika. NatronRenderer kończy się
# kodem 0 także po błędzie renderu, więc sukces rozpoznajemy po wierszach dziennika.
# Użycie: render-skryptu.sh SKRYPT.py NAZWA_WRITERA ZAKRES   (np. graf_obraz.py Write1 1-8:2)
# Skrypt dostaje parametry zmiennymi środowiska (WY, KOLOR itp.). Zakres idzie po skrypcie, bo zakres z krokiem
# podany przed skryptem jest połykany jako nazwa pliku wyjściowego.
set -uo pipefail
[ $# -eq 3 ] || { echo "użycie: render-skryptu.sh SKRYPT.py NAZWA_WRITERA ZAKRES" >&2; exit 2; }
skrypt=$1; writer=$2; zakres=$3
[ -f "$skrypt" ] || { echo "brak pliku skryptu: $skrypt" >&2; exit 2; }
praca=$(mktemp -d "${TMPDIR:-/tmp}/natron-home.XXXXXX")
dziennik="$praca/dziennik.txt"
trap 'rm -rf "$praca"' EXIT
HOME="$praca" OMP_NUM_THREADS=4 nice -n 10 timeout -k 10 "${LIMIT_NATRONA:-600}" \
  NatronRenderer -w "$writer" "$skrypt" "$zakres" >"$dziennik" 2>&1
kod=$?
if [ $kod -ne 0 ] || grep -qE 'Error while rendering|Persistent message|ERROR:|Traceback' "$dziennik" \
   || ! grep -q "$writer ==> Rendering finished" "$dziennik"; then
  echo "render nie powiódł się (kod $kod); istotne wiersze dziennika:" >&2
  grep -vE 'OpenGL|Loading|init.py|^$' "$dziennik" | tail -15 >&2
  exit 1
fi
grep -E "$writer ==> Rendering finished" "$dziennik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `natronrenderer` · danaco-id-1123 · plik `scripts/render-skryptu.sh`
