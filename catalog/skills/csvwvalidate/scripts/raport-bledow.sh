#!/bin/bash
# skill: csvwvalidate · danaco-id: danaco-id-0124 · program: csvwvalidate · plik: scripts/raport-bledow.sh
# Uruchamia csvwvalidate -v i skraca komunikaty (bez opisu Datatype); kod wyjścia jak csvwvalidate: 0, 1 albo 2.
set -uo pipefail
if [ "$#" -ne 1 ]; then
  echo "użycie: raport-bledow.sh METADANE.json" >&2
  exit 64
fi
wynik=$(csvwvalidate -v "$1" 2>&1)
kod=$?
printf '%s\n' "$wynik" | sed -E 's/ Datatype\(.*\); / ; /; s/ Datatype\(.*\)$//' | grep -v -E '^\s+(~|\^)|^Traceback|^  File ' | cut -c1-240
case "$kod" in
  0) echo "wynik: zgodne" ;;
  1) echo "wynik: błąd wartości, struktury albo pliku (kod 1); sprawdź wiersze z numerem wiersza lub wartością" ;;
  2) echo "wynik: błąd klucza głównego albo obcego (kod 2); wiersz podano w formacie plik:numer" ;;
  *) echo "wynik: kod $kod" ;;
esac
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csvwvalidate` · danaco-id-0124 · plik `scripts/raport-bledow.sh`
