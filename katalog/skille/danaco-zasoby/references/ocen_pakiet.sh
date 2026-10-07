#!/bin/bash
# Karta pakietu z polki web-biblioteki: wersja, licencja, peerDependencies, typy, rozmiar, ESM, liczba zaleznosci.
# Uzycie: ocen_pakiet.sh ID [ID ...]   (ID jak w danaco-zasoby, np. react:recharts)
M=/danaco/programy/zasoby/web-biblioteki/manifest.json
for id in "$@"; do
  sc=$(jq -r --arg i "$id" '.pozycje[]|select(.id==$i).sciezka' "$M")
  [ -n "$sc" ] && [ -d "$sc" ] || { echo "$id: brak w polce"; continue; }
  pj="$sc/package.json"
  typy=$(jq -r 'if (.types // .typings) then "tak" elif (.exports|tostring|test("\\.d\\.ts")) then "tak" else "?" end' "$pj")
  [ "$typy" = "?" ] && [ -d "$(dirname "$sc")/@types/$(basename "$sc")" ] && typy="@types"
  echo "== $id"
  jq -r '"wersja:     \(.version)\nlicencja:   \(.license // "BRAK POLA")\nesm:        \(if .type=="module" or .module or (.exports|tostring|test("import")) then "tak" else "nie (CJS)" end)\nzaleznosci: \((.dependencies // {})|length)\npeer:       \((.peerDependencies // {})|to_entries|map("\(.key)@\(.value)")|join(", "))"' "$pj"
  echo "typy TS:    $typy"
  echo "rozmiar:    $(du -shL "$sc" 2>/dev/null | cut -f1) (sam pakiet, bez zaleznosci)"
done
