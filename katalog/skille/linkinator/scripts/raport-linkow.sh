#!/usr/bin/env bash
# skill: linkinator
# danaco-id: danaco-id-1090
# program: linkinator
# plik: scripts/raport-linkow.sh
# Uruchamia linkinator z wyjściem JSON i drukuje zwięzły raport: liczba zepsutych, grupowanie po stronie nadrzędnej i statusie.
# Użycie: raport-linkow.sh LOKALIZACJA [dodatkowe opcje linkinatora, np. --skip wzorzec]
# LOKALIZACJA: katalog z zbudowaną stroną albo adres URL. Wynik pełny zapisuje w linkinator-wynik.json w bieżącym katalogu.
# Kod wyjścia: 0 brak zepsutych linków, 1 są zepsute, 2 błąd narzędzia lub brak wyniku.
set -uo pipefail

if [ "$#" -lt 1 ]; then
  echo "użycie: $0 LOKALIZACJA [opcje linkinatora]" >&2
  exit 64
fi
lokalizacja=$1; shift
nice -n 10 timeout 900 linkinator "$lokalizacja" --recurse --format json "$@" > linkinator-wynik.json 2> linkinator-bledy.txt
if ! jq -e '.links' linkinator-wynik.json > /dev/null 2>&1; then
  echo "linkinator nie zwrócił poprawnego JSON, błędy w linkinator-bledy.txt" >&2
  exit 2
fi
jq -r '"sprawdzono: \(.links|length), zepsute: \([.links[]|select(.state=="BROKEN")]|length), zaliczone: \(.passed)"' linkinator-wynik.json
jq -r '[.links[]|select(.state=="BROKEN")] | group_by(.parent)[] | "\(.[0].parent):", (.[] | "  [\(.status)] \(.url)")' linkinator-wynik.json
if [ "$(jq -r '.passed' linkinator-wynik.json)" = "true" ]; then exit 0; else exit 1; fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `linkinator` · danaco-id-1090 · plik `scripts/raport-linkow.sh`
