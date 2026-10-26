#!/usr/bin/env bash
# skill: segments
# danaco-id: danaco-id-0452
# program: segments
# plik: scripts/utworz-profil.sh
set -euo pipefail

if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]; then
  echo "użycie: utworz-profil.sh PLIK.tsv [czesciowy]" >&2
  exit 2
fi

plik="$1"
tryb="${2:-pelny}"

if [ -e "$plik" ]; then
  echo "plik już istnieje: $plik" >&2
  exit 1
fi

if [ "$tryb" != "pelny" ] && [ "$tryb" != "czesciowy" ]; then
  echo "nieznany tryb: $tryb (dozwolone: pelny, czesciowy)" >&2
  exit 2
fi

tabulator="$(printf '\t')"

{
  printf 'Grapheme%sIPA\n' "$tabulator"
  printf 'sz%sʂ\n' "$tabulator"
  printf 'cz%stʂ\n' "$tabulator"
  if [ "$tryb" = "pelny" ]; then
    printf 'a%sa\n' "$tabulator"
    printf 'w%sv\n' "$tabulator"
  fi
} > "$plik"

liczba="$(wc -l < "$plik" | tr -d '[:space:]')"
echo "zapisano $plik ($liczba wierszy)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `segments` · danaco-id-0452 · plik `scripts/utworz-profil.sh`
