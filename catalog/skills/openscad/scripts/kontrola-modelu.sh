#!/usr/bin/env bash
# skill: openscad · danaco-id: danaco-id-0024 · program: openscad · plik: scripts/kontrola-modelu.sh
# Eksport binarnego STL z przerwaniem na ostrzeżeniu i kontrolą obwiedni modelu.
# Użycie: kontrola-modelu.sh model.scad wynik.stl [SZER GL WYS] [-- -D 'zmienna=wartość' ...]
# Kod wyjścia: 0 model poprawny, 1 ostrzeżenie OpenSCAD albo niezgodne wymiary, 2 błąd wywołania.
set -euo pipefail
if [ $# -lt 2 ]; then
  echo "Użycie: $0 model.scad wynik.stl [SZER GL WYS] [-- opcje openscad]" >&2
  exit 2
fi
model=$1; wynik=$2; shift 2
oczekiwane=()
while [ $# -gt 0 ] && [ "$1" != "--" ]; do oczekiwane+=("$1"); shift; done
[ "${1:-}" = "--" ] && shift
podsumowanie=$(mktemp --suffix=.json)
dziennik=$(mktemp --suffix=.echo)
trap 'rm -f "$podsumowanie" "$dziennik"' EXIT
# Przebieg echo zapisuje ostrzeżenia do pliku; eksport geometrii przerwany przez --hardwarnings ich nie zapisuje.
if ! openscad --hardwarnings -o "$dziennik" "$@" "$model" 2>/dev/null; then
  echo "OpenSCAD zgłosił ostrzeżenie:" >&2
  cat "$dziennik" >&2
  exit 1
fi
openscad -q --hardwarnings -o "$wynik" --export-format binstl --summary all --summary-file "$podsumowanie" "$@" "$model"
python3 - "$podsumowanie" "${oczekiwane[@]}" <<'PY'
import json, sys
g = json.load(open(sys.argv[1]))["geometry"]
rozmiar = g["bounding_box"]["size"]
print("wymiary_mm", rozmiar, "scian", g["facets"])
if len(sys.argv) == 5:
    oczekiwane = [float(v) for v in sys.argv[2:5]]
    if any(abs(a - b) > 0.01 for a, b in zip(rozmiar, oczekiwane)):
        print("niezgodne z oczekiwanymi", oczekiwane, file=sys.stderr)
        sys.exit(1)
print("model poprawny")
PY
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `openscad` · danaco-id-0024 · plik `scripts/kontrola-modelu.sh`
