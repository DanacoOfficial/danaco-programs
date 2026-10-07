#!/usr/bin/env bash
# skill: dotenv
# danaco-id: danaco-id-0694
# program: dotenv
# plik: scripts/klucze-env.sh
set -euo pipefail

if [ "$#" -gt 1 ]; then
  echo "użycie: klucze-env.sh [PLIK]" >&2
  exit 2
fi

plik="${1:-.env}"

if [ ! -f "$plik" ]; then
  echo "brak pliku: $plik" >&2
  exit 1
fi

if [ ! -r "$plik" ]; then
  echo "plik nieczytelny: $plik" >&2
  exit 1
fi

awk '
  /^[[:space:]]*#/ { next }
  /^[[:space:]]*$/ { next }
  {
    wiersz = $0
    sub(/^[[:space:]]*export[[:space:]]+/, "", wiersz)
    indeks = index(wiersz, "=")
    if (indeks > 1) {
      nazwa = substr(wiersz, 1, indeks - 1)
      gsub(/[[:space:]]+$/, "", nazwa)
      print nazwa
    }
  }
' "$plik" | sort -u

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dotenv` · danaco-id-0694 · plik `scripts/klucze-env.sh`
