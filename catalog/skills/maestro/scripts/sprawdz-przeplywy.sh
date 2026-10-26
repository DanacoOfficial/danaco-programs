#!/usr/bin/env bash
# skill: maestro
# danaco-id: danaco-id-1037
# program: maestro
# plik: scripts/sprawdz-przeplywy.sh
# Sprawdza składnię wszystkich plików YAML przepływów Maestro w katalogu (maestro check-syntax, bez urządzenia).
# Użycie: sprawdz-przeplywy.sh KATALOG
# Kod wyjścia: 0 wszystkie poprawne, 1 co najmniej jeden niepoprawny, 2 błąd użycia.
set -uo pipefail

if [ "$#" -ne 1 ] || [ ! -d "$1" ]; then
  echo "BŁĄD: podaj katalog z plikami YAML przepływów" >&2
  exit 2
fi

razem=0
bledy=0
while IFS= read -r -d '' plik; do
  razem=$((razem + 1))
  if wynik=$(maestro check-syntax "$plik" 2>&1); then
    echo "OK  $plik"
  else
    echo "BLAD $plik"
    printf '%s\n' "$wynik" | grep -v '^$' | head -3 | sed 's/^/      /'
    bledy=$((bledy + 1))
  fi
done < <(find "$1" -maxdepth 2 \( -name '*.yaml' -o -name '*.yml' \) -print0 | sort -z)

echo "przepływy: $razem, błędy: $bledy"
[ "$bledy" -eq 0 ] && [ "$razem" -gt 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `maestro` · danaco-id-1037 · plik `scripts/sprawdz-przeplywy.sh`
