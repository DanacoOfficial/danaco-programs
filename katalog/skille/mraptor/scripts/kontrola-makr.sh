#!/bin/sh
# skill: mraptor
# danaco-id: danaco-id-0074
# program: mraptor
# plik: scripts/kontrola-makr.sh
#
# Uruchamia mraptor na każdym podanym pliku osobno i drukuje wiersz "plik: WERDYKT".
# Kod wyjścia: 20 gdy którykolwiek plik jest podejrzany, 10 gdy był błąd analizy
# (i żaden plik nie jest podejrzany), w pozostałych przypadkach 0.
# Użycie: kontrola-makr.sh PLIK...

if [ "$#" -eq 0 ]; then
  echo "Użycie: kontrola-makr.sh PLIK..." >&2
  exit 64
fi

katalog_skryptow=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
najgorszy=0

for plik in "$@"; do
  mraptor "$plik" >/dev/null 2>&1
  kod=$?
  werdykt=$(sh "$katalog_skryptow/ocena-kodu-mraptor.sh" "$kod")
  echo "$plik: $werdykt"
  if [ "$kod" -eq 20 ]; then
    najgorszy=20
  elif [ "$kod" -eq 10 ] && [ "$najgorszy" -ne 20 ]; then
    najgorszy=10
  fi
done

exit "$najgorszy"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mraptor` · danaco-id-0074 · plik `scripts/kontrola-makr.sh`
