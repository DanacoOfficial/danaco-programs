#!/bin/bash
# skill: photon
# danaco-id: danaco-id-0188
# program: photon
# plik: scripts/filtruj-zrzut.sh
# Użycie: bash filtruj-zrzut.sh "województwo opolskie" < zrzut.jsonl > wynik.jsonl
# Zostawia dwa pierwsze wiersze zrzutu Photona (NominatimDumpFile i CountryInfo, bez nich import się nie uda) oraz
# każdy wiersz z polem state:pl równym podanemu województwu. Czyta standardowe wejście, więc nadaje się do potoku
# ze strumieniem zrzutu: curl ... | zstd -dc | bash filtruj-zrzut.sh "województwo opolskie".
set -eu

wojewodztwo="${1:?podaj nazwe wojewodztwa, na przyklad: województwo opolskie}"
exec awk -v w="$wojewodztwo" 'NR <= 2 || index($0, "\"state:pl\":\"" w "\"")'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `photon` · danaco-id-0188 · plik `scripts/filtruj-zrzut.sh`
