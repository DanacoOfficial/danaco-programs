#!/bin/sh
# skill: mraptor
# danaco-id: danaco-id-0074
# program: mraptor
# plik: scripts/ocena-kodu-mraptor.sh
#
# Zamienia kod wyjścia programu mraptor na jednowyrazowy werdykt.
# Użycie: ocena-kodu-mraptor.sh KOD
# Kod wyjścia skryptu: 0 dla znanego kodu, 64 dla błędnego wywołania lub nieznanego kodu.

if [ "$#" -ne 1 ]; then
  echo "Użycie: ocena-kodu-mraptor.sh KOD" >&2
  exit 64
fi

case "$1" in
  0) echo "BRAK-MAKR" ;;
  1) echo "NIE-JEST-PLIKIEM-OFFICE" ;;
  2) echo "MAKRO-BEZ-OZNAK" ;;
  10) echo "BLAD-ANALIZY" ;;
  20) echo "PODEJRZANE" ;;
  *)
    echo "NIEZNANY-KOD-$1"
    exit 64
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mraptor` · danaco-id-0074 · plik `scripts/ocena-kodu-mraptor.sh`
