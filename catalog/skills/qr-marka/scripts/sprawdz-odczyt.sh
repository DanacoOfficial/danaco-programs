#!/usr/bin/env bash
# skill: qr-marka
# danaco-id: danaco-id-0602
# program: qr-marka
# plik: scripts/sprawdz-odczyt.sh
# Użycie: bash sprawdz-odczyt.sh kod.png "https://adres"
set -eu

if [ "$#" -ne 2 ]; then
  echo "użycie: sprawdz-odczyt.sh kod.png \"oczekiwana treść\"" >&2
  exit 2
fi

plik=$1
oczekiwana=$2

if [ ! -s "$plik" ]; then
  echo "brak pliku albo plik pusty: $plik" >&2
  exit 2
fi

# Komunikaty D-Bus ze standardowego wyjścia diagnostycznego zbarimg są nieszkodliwe,
# dlatego o wyniku decyduje wyłącznie odczytana treść.
if odczytana=$(zbarimg -q --raw "$plik" 2>/dev/null) && [ "$odczytana" = "$oczekiwana" ]; then
  echo "odczyt-zgodny"
else
  echo "odczyt-niezgodny"
  exit 1
fi

# Skill `qr-marka` · danaco-id-0602 · plik `scripts/sprawdz-odczyt.sh`
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
