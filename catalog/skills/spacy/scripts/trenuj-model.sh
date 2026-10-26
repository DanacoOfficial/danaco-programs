#!/usr/bin/env bash
# skill: spacy
# danaco-id: danaco-id-0454
# program: spacy
# plik: scripts/trenuj-model.sh
set -euo pipefail

if [ "$#" -ne 4 ]; then
  echo "użycie: trenuj-model.sh KONFIGURACJA.cfg TRENINGOWE.spacy ROZWOJOWE.spacy KATALOG_MODELU" >&2
  exit 2
fi

konfiguracja="$1"
treningowe="$2"
rozwojowe="$3"
katalog="$4"

for wymagany in "$konfiguracja" "$treningowe" "$rozwojowe"; do
  if [ ! -f "$wymagany" ]; then
    echo "brak pliku: $wymagany" >&2
    exit 1
  fi
done

if [ -e "$katalog" ]; then
  echo "katalog modelu już istnieje: $katalog" >&2
  exit 1
fi

spacy train "$konfiguracja" --paths.train "$treningowe" --paths.dev "$rozwojowe" -o "$katalog"

echo "trening zakończony: $katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `spacy` · danaco-id-0454 · plik `scripts/trenuj-model.sh`
