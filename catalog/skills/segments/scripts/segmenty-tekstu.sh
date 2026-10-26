#!/usr/bin/env bash
# skill: segments
# danaco-id: danaco-id-0452
# program: segments
# plik: scripts/segmenty-tekstu.sh
set -euo pipefail

if [ "$#" -lt 1 ] || [ "$#" -gt 3 ]; then
  echo "użycie: segmenty-tekstu.sh TEKST [PROFIL.tsv [KOLUMNA]]" >&2
  exit 2
fi

tekst="$1"
profil="${2:-}"
kolumna="${3:-IPA}"

if [ -z "$tekst" ]; then
  echo "pusty tekst" >&2
  exit 2
fi

if [ -z "$profil" ]; then
  printf '%s\n' "$tekst" | segments tokenize
  exit 0
fi

if [ ! -f "$profil" ]; then
  echo "brak profilu: $profil" >&2
  exit 1
fi

naglowek="$(head -n 1 "$profil")"
case "$naglowek" in
  Grapheme*) ;;
  *)
    echo "profil musi zaczynać się od kolumny Grapheme: $profil" >&2
    exit 1
    ;;
esac

printf '%s\n' "$tekst" | segments --profile "$profil" --mapping "$kolumna" tokenize

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `segments` · danaco-id-0452 · plik `scripts/segmenty-tekstu.sh`
