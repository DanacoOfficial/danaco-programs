#!/bin/sh
# skill: tezaurus
# danaco-id: danaco-id-0458
# program: tezaurus
# plik: scripts/lista-synonimow.sh
#
# Wypisuje synonimy słowa bez wpisów z kwalifikatorami w nawiasach (pojęcia podrzędne i nadrzędne, rejestr
# potoczny, przestarzały, książkowy), posortowane i bez powtórzeń. Gdy słowa nie ma w tezaurusie, wypisuje
# brak-w-tezaurusie i kończy się kodem 1. Słowo podaj w formie podstawowej.
# Użycie: lista-synonimow.sh SLOWO

if [ "$#" -ne 1 ]; then
  echo "Użycie: lista-synonimow.sh SLOWO" >&2
  exit 64
fi

wynik=$(tezaurus --json "$1" 2>&1)

if ! printf '%s' "$wynik" | jq -e 'type == "array" and length > 0' > /dev/null 2>&1; then
  echo "brak-w-tezaurusie"
  exit 1
fi

printf '%s' "$wynik" | jq -r '.[].synonimy[]' | grep -v '(' | sort -u

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tezaurus` · danaco-id-0458 · plik `scripts/lista-synonimow.sh`
