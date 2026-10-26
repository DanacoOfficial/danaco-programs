#!/usr/bin/env bash
# skill: dotenv
# danaco-id: danaco-id-0694
# program: dotenv
# plik: scripts/porownaj-klucze.sh
set -euo pipefail

if [ "$#" -ne 2 ]; then
  echo "użycie: porownaj-klucze.sh WZOR PLIK" >&2
  exit 2
fi

wzor="$1"
plik="$2"
katalog_skryptow="$(cd "$(dirname "$0")" && pwd)"

for kandydat in "$wzor" "$plik"; do
  if [ ! -f "$kandydat" ]; then
    echo "brak pliku: $kandydat" >&2
    exit 1
  fi
done

wymagane="$(bash "$katalog_skryptow/klucze-env.sh" "$wzor")"
obecne="$(bash "$katalog_skryptow/klucze-env.sh" "$plik")"

brakujace="$(comm -23 <(printf '%s\n' "$wymagane") <(printf '%s\n' "$obecne"))"
nadmiarowe="$(comm -13 <(printf '%s\n' "$wymagane") <(printf '%s\n' "$obecne"))"

liczba_brakujacych=0
if [ -n "$brakujace" ]; then
  while IFS= read -r klucz; do
    echo "brakuje: $klucz"
    liczba_brakujacych=$((liczba_brakujacych + 1))
  done <<< "$brakujace"
fi

if [ -n "$nadmiarowe" ]; then
  while IFS= read -r klucz; do
    echo "nadmiarowy: $klucz"
  done <<< "$nadmiarowe"
fi

if [ "$liczba_brakujacych" -eq 0 ]; then
  echo "komplet kluczy"
  exit 0
fi

echo "brakujących kluczy: $liczba_brakujacych"
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dotenv` · danaco-id-0694 · plik `scripts/porownaj-klucze.sh`
