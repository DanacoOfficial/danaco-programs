#!/bin/sh
# skill: msodde
# danaco-id: danaco-id-0075
# program: msodde
# plik: scripts/przesiew-dde.sh
#
# Uruchamia msodde na każdym podanym pliku osobno i drukuje wiersz "plik: WERDYKT".
# Werdykt LACZA-DDE oznacza, że pod nagłówkiem "DDE Links:" pojawiły się wiersze,
# BRAK-LACZ-DDE oznacza pustą listę. Kod wyjścia: 20 gdy którykolwiek plik ma łącza, w
# pozostałych przypadkach 0.
# Użycie: przesiew-dde.sh PLIK...

if [ "$#" -eq 0 ]; then
  echo "Użycie: przesiew-dde.sh PLIK..." >&2
  exit 64
fi

wynik=0

for plik in "$@"; do
  lacza=$(msodde "$plik" 2>/dev/null | sed -n '/^DDE Links:/,$p' | tail -n +2 | sed '/^[[:space:]]*$/d')
  if [ -n "$lacza" ]; then
    echo "$plik: LACZA-DDE"
    wynik=20
  else
    echo "$plik: BRAK-LACZ-DDE"
  fi
done

exit "$wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `msodde` · danaco-id-0075 · plik `scripts/przesiew-dde.sh`
