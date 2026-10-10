#!/usr/bin/env bash
# skill: cffi-gen-src
# danaco-id: danaco-id-0662
# program: cffi-gen-src
# plik: scripts/generuj-i-zbuduj.sh
# Generuje źródło C wiązania CFFI ze skryptu z obiektem ffibuilder, kompiluje je do modułu rozszerzenia
# i sprawdza, że moduł da się zaimportować. Wynik trafia do podanego katalogu.
# Użycie: generuj-i-zbuduj.sh SKRYPT.py KATALOG_WYJSCIOWY [BIBLIOTEKA_LINKERA...]
# Kody wyjścia: 0 moduł zbudowany i zaimportowany, 1 błąd budowy, 2 błąd użycia.
set -euo pipefail

skrypt=${1:-}
wyjscie=${2:-}
if [ ! -f "$skrypt" ] || [ -z "$wyjscie" ]; then
  echo "BŁĄD: użycie: generuj-i-zbuduj.sh SKRYPT.py KATALOG_WYJSCIOWY [BIBLIOTEKA...]" >&2
  exit 2
fi
shift 2
mkdir -p "$wyjscie"

modul=$(sed -n 's/.*set_source("\([^"]*\)".*/\1/p' "$skrypt" | head -n 1)
if [ -z "$modul" ]; then
  echo "BŁĄD: w skrypcie brak wywołania set_source(\"nazwa\", ...) z nazwą w cudzysłowie" >&2
  exit 2
fi

zrodlo="$wyjscie/$modul.c"
cffi-gen-src exec-python "$skrypt" "$zrodlo" > /dev/null 2>&1
naglowki=$(python3 -I -c 'import sysconfig; print(sysconfig.get_path("include"))')
koncowka=$(python3 -I -c 'import sysconfig; print(sysconfig.get_config_var("EXT_SUFFIX"))')
biblioteki=()
for nazwa in "$@"; do biblioteki+=("-l$nazwa"); done
gcc -shared -fPIC -O2 -I"$naglowki" "$zrodlo" -o "$wyjscie/$modul$koncowka" "${biblioteki[@]}"
(cd "$wyjscie" && python3 -I -c "import sys; sys.path.insert(0, '.'); import $modul; print('zaimportowano', $modul.__name__)")
echo "źródło: $zrodlo ($(stat -c %s "$zrodlo") B)"
echo "moduł: $wyjscie/$modul$koncowka"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cffi-gen-src` · danaco-id-0662 · plik `scripts/generuj-i-zbuduj.sh`
