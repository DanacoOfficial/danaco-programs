#!/usr/bin/env bash
# skill: spacy
# danaco-id: danaco-id-0454
# program: spacy
# plik: scripts/przygotuj-konfiguracje.sh
set -euo pipefail

if [ "$#" -lt 1 ] || [ "$#" -gt 3 ]; then
  echo "użycie: przygotuj-konfiguracje.sh PLIK.cfg [JĘZYK [POTOK]]" >&2
  exit 2
fi

plik="$1"
jezyk="${2:-pl}"
potok="${3:-ner}"

if [ -e "$plik" ]; then
  echo "plik już istnieje: $plik" >&2
  exit 1
fi

spacy init config "$plik" --lang "$jezyk" --pipeline "$potok"

if [ ! -s "$plik" ]; then
  echo "konfiguracja nie powstała: $plik" >&2
  exit 1
fi

liczba="$(wc -l < "$plik" | tr -d '[:space:]')"
echo "zapisano $plik ($liczba wierszy, język $jezyk, potok $potok)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `spacy` · danaco-id-0454 · plik `scripts/przygotuj-konfiguracje.sh`
