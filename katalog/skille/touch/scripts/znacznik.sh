#!/usr/bin/env bash
# skill: touch
# danaco-id: danaco-id-0353
# program: touch
# plik: scripts/znacznik.sh
# Obsługuje pusty plik znacznika (np. .gotowe) między krokami skryptu.
# Użycie: znacznik.sh USTAW|SPRAWDZ|USUN PLIK ; SPRAWDZ kończy się kodem 0, gdy znacznik istnieje, 1 gdy go nie ma
akcja="${1:?podaj akcję: USTAW, SPRAWDZ albo USUN}"
plik="${2:?podaj plik znacznika}"
case "$akcja" in
  USTAW)
    mkdir -p "$(dirname "$plik")"
    touch -- "$plik"
    echo "znacznik ustawiony: ${plik}"
    ;;
  SPRAWDZ)
    if [ -e "$plik" ]; then
      echo "znacznik istnieje: ${plik}"
    else
      echo "brak znacznika: ${plik}"
      exit 1
    fi
    ;;
  USUN)
    rm -f -- "$plik"
    echo "znacznik usunięty: ${plik}"
    ;;
  *)
    echo "BŁĄD: nieznana akcja ${akcja}" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `touch` · danaco-id-0353 · plik `scripts/znacznik.sh`
