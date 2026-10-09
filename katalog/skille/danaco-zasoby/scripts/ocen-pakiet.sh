#!/bin/bash
# skill: danaco-zasoby
# danaco-id: danaco-id-0100
# program: danaco-zasoby
# plik: scripts/ocen-pakiet.sh
#
# Karta pakietu z półki web-biblioteki: wersja, licencja, peerDependencies, typy, rozmiar, ESM,
# liczba zależności. Użycie: ocen-pakiet.sh ID [ID ...]  (ID jak w danaco-zasoby, np. react:recharts)

MANIFEST=/danaco-nexus/danaco-programs/zasoby/web-biblioteki/manifest.json

for id in "$@"; do
  sciezka=$(jq -r --arg i "$id" '.pozycje[]|select(.id==$i).sciezka' "$MANIFEST")
  [ -n "$sciezka" ] && [ -d "$sciezka" ] || { echo "$id: brak w polce"; continue; }
  plik_pakietu="$sciezka/package.json"
  typy=$(jq -r 'if (.types // .typings) then "tak" elif (.exports|tostring|test("\\.d\\.ts")) then "tak" else "?" end' "$plik_pakietu")
  [ "$typy" = "?" ] && [ -d "$(dirname "$sciezka")/@types/$(basename "$sciezka")" ] && typy="@types"
  echo "== $id"
  jq -r '"wersja:     \(.version)\nlicencja:   \(.license // "BRAK POLA")\nesm:        \(if .type=="module" or .module or (.exports|tostring|test("import")) then "tak" else "nie (CJS)" end)\nzaleznosci: \((.dependencies // {})|length)\npeer:       \((.peerDependencies // {})|to_entries|map("\(.key)@\(.value)")|join(", "))"' "$plik_pakietu"
  echo "typy TS:    $typy"
  echo "rozmiar:    $(du -shL "$sciezka" 2>/dev/null | cut -f1) (sam pakiet, bez zaleznosci)"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-zasoby` · danaco-id-0100 · plik `scripts/ocen-pakiet.sh`
