#!/bin/sh
# skill: bielik
# danaco-id: danaco-id-0031
# program: bielik
# plik: scripts/sprawdz-odpowiedz.sh
#
# Użycie: sprawdz-odpowiedz.sh plik [--czysty]
# Sprawdza, czy odpowiedź bielik jest pełna (znacznik końca generacji na końcu).
# Wypisuje odpowiedz-pelna albo odpowiedz-uciete (kod wyjścia 1). Z opcją --czysty
# wypisuje odpowiedź bez znacznika, gotową do dalszego przetwarzania.
set -eu
plik="${1:?podaj plik z odpowiedzią bielik}"
if ! grep -q '\[end of text\]' "$plik"; then
  echo odpowiedz-uciete
  exit 1
fi
if [ "${2:-}" = "--czysty" ]; then
  sed 's/ \[end of text\]//' "$plik"
else
  echo odpowiedz-pelna
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bielik` · danaco-id-0031 · plik `scripts/sprawdz-odpowiedz.sh`
