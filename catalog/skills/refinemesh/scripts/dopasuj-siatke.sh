#!/usr/bin/env bash
# skill: refinemesh
# danaco-id: danaco-id-0004
# program: RefineMesh
# plik: scripts/dopasuj-siatke.sh
# Uruchamia RefineMesh z limitem wątków, nice i limitem czasu, w katalogu projektu (tam program szuka images/),
# przenosi dziennik z katalogu projektu do katalogu tymczasowego i wypisuje liczebność wyniku oraz czas.
# Użycie: dopasuj-siatke.sh PROJEKT.mvs SIATKA.ply WYNIK.mvs [opcje RefineMesh...]
# Zmienne: WATKI (domyślnie 4), LIMIT_S (domyślnie 3600). Kod 0 = siatka zapisana, 1 = brak wyniku, 2 = zły argument.
set -euo pipefail
[ $# -ge 3 ] || { echo "użycie: dopasuj-siatke.sh PROJEKT.mvs SIATKA.ply WYNIK.mvs [opcje]" >&2; exit 2; }
projekt=$(realpath "$1"); siatka=$(realpath "$2"); wynik=$(realpath -m "$3"); shift 3
[ -f "$projekt" ] || { echo "brak pliku projektu: $projekt" >&2; exit 2; }
[ -f "$siatka" ] || { echo "brak pliku siatki: $siatka" >&2; exit 2; }
katalog=$(dirname "$projekt")
[ -d "$katalog/images" ] || { echo "brak katalogu images/ obok projektu: program zawiesza się na błędzie ładowania zdjęcia" >&2; exit 2; }
roboczy=$(mktemp -d "${TMPDIR:-/tmp}/refinemesh.XXXXXX")
trap 'rm -rf "$roboczy"' EXIT
touch "$roboczy/znacznik"
start=$(date +%s)
(cd "$katalog" && nice -n 10 timeout "${LIMIT_S:-3600}" RefineMesh "$projekt" --mesh-file "$siatka" -o "$wynik" \
  --max-threads "${WATKI:-4}" "$@" > "$roboczy/przebieg.txt" 2>&1) || true
stop=$(date +%s)
find "$katalog" -maxdepth 1 -name 'RefineMesh-*.log' -newer "$roboczy/znacznik" -exec mv {} "$roboczy/" \;
linia=$(grep -a "saved:" "$roboczy/przebieg.txt" | tail -n 1 || true)
if [ -z "$linia" ]; then
  echo "RefineMesh nie zapisał siatki; koniec dziennika:" >&2
  tail -n 8 "$roboczy/przebieg.txt" >&2
  exit 1
fi
echo "$linia"
echo "czas: $((stop - start)) s"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `refinemesh` · danaco-id-0004 · plik `scripts/dopasuj-siatke.sh`
