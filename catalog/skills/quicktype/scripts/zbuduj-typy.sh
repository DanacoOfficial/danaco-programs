#!/bin/bash
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/zbuduj-typy.sh
# Powtarzalny potok: próbki JSON -> schemat surowy -> schemat dopracowany -> typy w wybranych językach.
# Użycie: zbuduj-typy.sh -p KATALOG_PROBEK -t TYP -o KATALOG_WYNIKOW [-d PLIK_POPRAWEK] [-l ts,go,python] [--sprawdz]
#   -p  katalog z próbkami *.json (kilka prawdziwych odpowiedzi, nie jedna)
#   -t  nazwa typu głównego (--top-level)
#   -o  katalog wyniku: schemat.surowy.json, schemat.json i pliki <typ>.gen.<rozszerzenie>
#   -d  plik poprawek dla dopracuj-schemat.py (nazwy, wyliczenia, wzorce)
#   -l  języki po przecinku: ts, zod, go, python, rust, kotlin, csharp, java, swift (domyślnie ts)
#   --sprawdz  nie zapisuje: generuje do katalogu tymczasowego i porównuje z -o (kod 1 przy rozjeździe)
# Schemat surowy powstaje bez wnioskowania wyliczeń, UUID oraz liczb i wartości logicznych zapisanych jako napisy:
# wyliczenia, wzorce i formaty dodaje wyłącznie plik poprawek.
# Kod wyjścia: 0 powodzenie, 1 rozjazd (--sprawdz) albo ostrzeżenie quicktype, 2 błąd użycia.
set -euo pipefail

skrypty=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
probki="" typ="" wynik="" poprawki="" jezyki="ts" sprawdz=0
while [ $# -gt 0 ]; do
  case "$1" in
    -p) probki=$2; shift 2 ;;
    -t) typ=$2; shift 2 ;;
    -o) wynik=$2; shift 2 ;;
    -d) poprawki=$2; shift 2 ;;
    -l) jezyki=$2; shift 2 ;;
    --sprawdz) sprawdz=1; shift ;;
    *) echo "nieznany argument: $1" >&2; exit 2 ;;
  esac
done
[ -n "$probki" ] && [ -n "$typ" ] && [ -n "$wynik" ] || { echo "wymagane: -p, -t, -o" >&2; exit 2; }
ls "$probki"/*.json > /dev/null 2>&1 || { echo "brak plików *.json w $probki" >&2; exit 2; }

if [ "$sprawdz" = 1 ]; then
  cel=$(mktemp -d)
  trap 'rm -r "$cel"' EXIT
else
  cel=$wynik
  mkdir -p "$cel"
fi

ostrzezenia=$(mktemp)
trap 'rm -f "$ostrzezenia"; [ "$sprawdz" = 1 ] && rm -r "$cel" || true' EXIT

quicktype -l schema --top-level "$typ" --no-enums --no-integer-strings --no-boolean-strings --no-uuids "$probki"/*.json -o "$cel/schemat.surowy.json" 2> "$ostrzezenia"
if [ -n "$poprawki" ]; then
  python3 -I "$skrypty/dopracuj-schemat.py" "$cel/schemat.surowy.json" "$poprawki" -o "$cel/schemat.json"
else
  cp "$cel/schemat.surowy.json" "$cel/schemat.json"
fi

nazwa=$(printf '%s' "$typ" | sed -E 's/([a-z0-9])([A-Z])/\1_\2/g' | tr '[:upper:]' '[:lower:]')
IFS=',' read -ra lista <<< "$jezyki"
for jezyk in "${lista[@]}"; do
  case "$jezyk" in
    ts) lang=ts; plik="$nazwa.gen.ts"; opcje=() ;;
    zod) lang=typescript-zod; plik="$nazwa.zod.gen.ts"; opcje=() ;;
    go) lang=go; plik="${nazwa}_gen.go"; opcje=(--package model) ;;
    python) lang=python; plik="${nazwa}_gen.py"; opcje=(--no-date-times) ;;
    rust) lang=rust; plik="${nazwa}_gen.rs"; opcje=(--visibility public) ;;
    kotlin) lang=kotlin; plik="${typ}.gen.kt"; opcje=() ;;
    csharp) lang=csharp; plik="${typ}.gen.cs"; opcje=() ;;
    java) lang=java; plik="${typ}.gen.java"; opcje=() ;;
    swift) lang=swift; plik="${typ}.gen.swift"; opcje=() ;;
    *) echo "nieobsługiwany język: $jezyk" >&2; exit 2 ;;
  esac
  quicktype -s schema "$cel/schemat.json" -l "$lang" --top-level "$typ" "${opcje[@]}" -o "$cel/$plik" 2>> "$ostrzezenia"
done

if grep -q 'Issue in line' "$ostrzezenia"; then
  echo "quicktype zgłosił ostrzeżenia (pole zawsze null albo za mało próbek):" >&2
  cat "$ostrzezenia" >&2
  exit 1
fi

if [ "$sprawdz" = 1 ]; then
  if diff -r -q "$cel" "$wynik" > /dev/null 2>&1; then
    echo "wygenerowane pliki zgodne z próbkami i poprawkami"
  else
    echo "ROZJAZD: pliki w $wynik różnią się od wyniku generatora:" >&2
    diff -r -q "$cel" "$wynik" >&2 || true
    exit 1
  fi
else
  echo "zapisano w $wynik: $(cd "$cel" && ls | paste -sd' ')"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/zbuduj-typy.sh`
