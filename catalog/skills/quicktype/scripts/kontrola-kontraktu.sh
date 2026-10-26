#!/bin/bash
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/kontrola-kontraktu.sh
# Maszynowa ocena wygenerowanego kontraktu przed oddaniem: schemat względem świeżych odpowiedzi,
# konwerter TypeScript względem tych samych odpowiedzi i brak typów "dowolnych" w wygenerowanych plikach.
# Użycie: kontrola-kontraktu.sh -s SCHEMAT.json -p KATALOG_ODPOWIEDZI [-g PLIK.gen.ts -t TYP] [PLIK_WYGENEROWANY ...]
# Progi: 0 odpowiedzi niezgodnych ze schematem, 0 odrzuconych przez konwerter, 0 typów dowolnych,
# co najmniej 200 odpowiedzi w sprawdzianie. Kod wyjścia: 0 wszystkie progi spełnione, 1 próg niespełniony, 2 błąd użycia.
set -euo pipefail
export PYTHONWARNINGS=ignore::DeprecationWarning
skrypty=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
schemat="" odpowiedzi="" konwerter="" typ=""
while getopts "s:p:g:t:" opcja; do
  case "$opcja" in
    s) schemat=$OPTARG ;;
    p) odpowiedzi=$OPTARG ;;
    g) konwerter=$OPTARG ;;
    t) typ=$OPTARG ;;
    *) echo "użycie: kontrola-kontraktu.sh -s SCHEMAT -p ODPOWIEDZI [-g PLIK.gen.ts -t TYP] [PLIK ...]" >&2; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
[ -f "$schemat" ] && [ -d "$odpowiedzi" ] || { echo "wymagane: -s SCHEMAT i -p KATALOG_ODPOWIEDZI" >&2; exit 2; }
if [ -n "$konwerter" ] && [ -z "$typ" ]; then
  echo "przy -g wymagane -t TYP" >&2
  exit 2
fi

wynik=0
liczba=$(find "$odpowiedzi" -maxdepth 1 -name '*.json' | wc -l)
if [ "$liczba" -lt 200 ]; then
  echo "BLAD  sprawdzian ma $liczba odpowiedzi, wymagane co najmniej 200"
  wynik=1
else
  echo "OK    sprawdzian: $liczba świeżych odpowiedzi"
fi

argumenty=()
for plik in "$odpowiedzi"/*.json; do
  argumenty+=(-i "$plik")
done
raport=$(jsonschema -o pretty "${argumenty[@]}" "$schemat" 2>&1 || true)
niezgodne=$(printf '%s\n' "$raport" | { grep -E '^===\[ValidationError\]' || true; } | sed -E 's/.*\(([^)]*)\).*/\1/' | sort -u | wc -l)
if [ "$niezgodne" -eq 0 ]; then
  echo "OK    schemat: 0 z $liczba odpowiedzi niezgodnych"
else
  pierwsza=$(printf '%s\n' "$raport" | { grep -E '^===\[ValidationError\]' || true; } | sed -E 's/.*\(([^)]*)\).*/\1/' | sort -u | head -1)
  echo "BLAD  schemat: $niezgodne z $liczba odpowiedzi niezgodnych, pierwsza: $pierwsza"
  jsonschema -i "$pierwsza" -F '      {error.json_path} {error.validator}: {error.message}'$'\n' "$schemat" 2>&1 | head -3 || true
  wynik=1
fi

if [ -n "$konwerter" ]; then
  if podsumowanie=$(node "$skrypty/pomiar-odrzucen.mjs" "$konwerter" "$typ" "$odpowiedzi"); then
    echo "OK    konwerter TypeScript: 0 odrzuconych"
  else
    echo "BLAD  konwerter TypeScript: $podsumowanie"
    wynik=1
  fi
fi

typy_dowolne() {
  case "$1" in
    *.ts) sed '/^\/\/ Converts JSON strings to\/from your types/,$d' "$1" | grep -c -E '(: |<)(any|unknown)\b' || true ;;
    *.go) grep -c 'interface{}' "$1" || true ;;
    *.rs) grep -c 'serde_json::Value' "$1" || true ;;
    *.py) grep -c -E '^    [a-z_0-9]+: (Any|Optional\[Any\])' "$1" || true ;;
    *) echo 0 ;;
  esac
}
dowolne=0
for plik in "$@"; do
  trafienia=$(typy_dowolne "$plik")
  if [ "$trafienia" -gt 0 ]; then
    echo "BLAD  $plik: $trafienia pól z typem dowolnym (pole zawsze null w próbkach albo brak typu w poprawkach)"
    dowolne=$((dowolne + trafienia))
  fi
done
if [ "$#" -gt 0 ] && [ "$dowolne" -eq 0 ]; then
  echo "OK    typy dowolne: 0 w $# plikach"
fi
[ "$dowolne" -gt 0 ] && wynik=1
[ "$wynik" -eq 0 ] && echo "WYNIK: OK" || echo "WYNIK: BLAD"
exit "$wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/kontrola-kontraktu.sh`
