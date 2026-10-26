#!/bin/bash
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/mnoznik-generatorow.sh
# Uruchamia generatory z jednego kontraktu faktur (assets/kontrakt-faktur) i wypisuje, ile wierszy
# kodu powstaje z ilu wierszy wejścia: sqlc, oapi-codegen, openapi-generator, kiota, buf, quicktype.
# Użycie: mnoznik-generatorow.sh KATALOG_ROBOCZY
set -euo pipefail
export LC_ALL=C GOTOOLCHAIN=local GOPROXY=off
skrypty=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
paczka=$(dirname "$skrypty")
katalog=$(mkdir -p "${1:?podaj katalog roboczy}" && cd "$1" && pwd)
cp -r "$paczka/assets/kontrakt-faktur/." "$katalog/"
cd "$katalog"
printf 'module probka\n\ngo 1.26\n' > go.mod
printf 'package: faktury\noutput: faktury/gen.go\ngenerate:\n  models: true\n  client: true\n  std-http-server: true\n  strict-server: true\n' > oapi.yaml
mkdir -p faktury

python3 -I "$skrypty/generuj-probki.py" probki -n 12 > /dev/null
cp "$paczka/assets/poprawki-faktura.json" poprawki.json

wiersze() { find "$@" -type f \( -name '*.py' -o -name '*.pyi' -o -name '*.ts' -o -name '*.go' -o -name '*.rs' \) -exec cat {} + | wc -l; }
pliki() { find "$@" -type f \( -name '*.py' -o -name '*.pyi' -o -name '*.ts' -o -name '*.go' -o -name '*.rs' \) | wc -l; }
# Wiersze wejścia bez nagłówka i stopki paczki (komentarze "skill:", "danaco-id:", "plik:", stopka, klucze _skill i _stopka).
razem() {
  local plik suma=0 liczba
  for plik in "$@"; do
    liczba=$(grep -v -E '^(#|//|--) (skill: quicktype|danaco-id:|program: quicktype|plik: |© 2025|Skill `quicktype`)|"_skill"|"_stopka"' "$plik" | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}' | wc -l)
    suma=$((suma + liczba))
  done
  echo "$suma"
}
sekundy() { date +%s.%N; }

wiersz() {
  local narzedzie=$1 wejscie=$2 wyjscie=$3 pliki_wyj=$4 czas=$5 sprawdzenie=$6
  printf '%-36s %6s %8s %6s %7.2f  %5.1fx  %s\n' "$narzedzie" "$wejscie" "$wyjscie" "$pliki_wyj" "$czas" "$(echo "$wyjscie / $wejscie" | bc -l)" "$sprawdzenie"
}

printf '%-36s %6s %8s %6s %7s  %6s  %s\n' "narzędzie" "wej." "wyj." "pliki" "czas[s]" "mnożn." "sprawdzenie"

s=$(sekundy); sqlc generate > /dev/null
cz=$(echo "$(sekundy) - $s" | bc)
sprawdzenie=$(go vet ./db/ > /dev/null 2>&1 && echo "go vet bez błędów" || echo "go vet: błędy")
wiersz "sqlc (SQLite, Go)" "$(razem schema.sql queries.sql sqlc.yaml)" "$(wiersze db)" "$(pliki db)" "$cz" "$sprawdzenie"

s=$(sekundy); oapi-codegen -config oapi.yaml openapi.yaml > /dev/null 2>&1
cz=$(echo "$(sekundy) - $s" | bc)
wiersz "oapi-codegen (Go, strict)" "$(razem openapi.yaml oapi.yaml)" "$(wiersze faktury)" "$(pliki faktury)" "$cz" "modele, klient, serwer"

for gen in python typescript-fetch go; do
  s=$(sekundy); openapi-generator generate -i openapi.yaml -g "$gen" -o "og-$gen" > /dev/null 2>&1
  cz=$(echo "$(sekundy) - $s" | bc)
  sprawdzenie="klient"
  if [ "$gen" = typescript-fetch ]; then
    printf '{"compilerOptions":{"strict":true,"noEmit":true,"target":"es2022","module":"esnext","moduleResolution":"bundler","lib":["es2022","dom"],"skipLibCheck":true},"include":["**/*.ts"]}' > "og-$gen/tsconfig.json"
    sprawdzenie=$(cd "og-$gen" && tsc -p . --pretty false > /dev/null 2>&1 && echo "tsc bez błędów" || echo "tsc: błędy")
  fi
  wiersz "openapi-generator ($gen)" "$(razem openapi.yaml)" "$(wiersze "og-$gen")" "$(pliki "og-$gen")" "$cz" "$sprawdzenie"
done

for jezyk in python typescript; do
  s=$(sekundy); kiota generate -l "$jezyk" -d openapi.yaml -o "kiota-$jezyk" -c FakturyKlient -n faktury_k --clean-output > /dev/null 2>&1
  cz=$(echo "$(sekundy) - $s" | bc)
  wiersz "kiota ($jezyk)" "$(razem openapi.yaml)" "$(wiersze "kiota-$jezyk")" "$(pliki "kiota-$jezyk")" "$cz" "klient z pakietami kiota"
done

s=$(sekundy); buf generate > /dev/null 2>&1
cz=$(echo "$(sekundy) - $s" | bc)
wiersz "buf (Protobuf, Python)" "$(razem faktury.proto buf.gen.yaml)" "$(wiersze gen)" "$(pliki gen)" "$cz" "wymaga pakietu protobuf"

s=$(sekundy); "$skrypty/zbuduj-typy.sh" -p probki -t Faktura -o kontrakt -d poprawki.json -l ts,go,python > /dev/null
cz=$(echo "$(sekundy) - $s" | bc)
printf '{"compilerOptions":{"strict":true,"noEmit":true,"target":"es2022","module":"esnext","moduleResolution":"bundler","allowImportingTsExtensions":true},"files":["faktura.gen.ts"]}' > kontrakt/tsconfig.json
sprawdzenie=$(cd kontrakt && tsc -p . --pretty false > /dev/null 2>&1 && echo "tsc bez błędów" || echo "tsc: błędy")
wiersz "quicktype (TS, Go, Python)" "$(razem poprawki.json)" "$(wiersze kontrakt)" "$(pliki kontrakt)" "$cz" "$sprawdzenie; wej. to poprawki, próbki zbiera API"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/mnoznik-generatorow.sh`
