#!/bin/sh
# skill: tippecanoe
# danaco-id: danaco-id-0225
# program: tippecanoe
# plik: scripts/buduj-kafelki.sh
#
# Buduje kafelki wektorowe z GeoJSON: przekierowuje dziennik do pliku WYJSCIE.log, a na ekran
# drukuje tylko wiersze podsumowania. Pliki tymczasowe trafiają do $TMPDIR. Kod wyjścia to kod
# programu tippecanoe. Dodatkowe opcje (np. -zg, --simplification=10) podaj po argumentach.
# Użycie: buduj-kafelki.sh WYJSCIE.pmtiles WARSTWA WEJSCIE.geojson [OPCJE...]

if [ "$#" -lt 3 ]; then
  echo "Użycie: buduj-kafelki.sh WYJSCIE WARSTWA WEJSCIE [OPCJE...]" >&2
  exit 64
fi

wyjscie="$1"
warstwa="$2"
wejscie="$3"
shift 3

katalog_roboczy="${TMPDIR:-.}"
dziennik="$wyjscie.log"

tippecanoe -o "$wyjscie" -l "$warstwa" -t "$katalog_roboczy" --force "$@" "$wejscie" > "$dziennik" 2>&1
kod=$?

grep -E 'features,|Choosing a maxzoom|error|Error' "$dziennik"
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tippecanoe` · danaco-id-0225 · plik `scripts/buduj-kafelki.sh`
