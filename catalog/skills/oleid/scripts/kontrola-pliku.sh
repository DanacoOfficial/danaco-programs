#!/usr/bin/env bash
# skill: oleid
# danaco-id: danaco-id-0077
# program: oleid
# plik: scripts/kontrola-pliku.sh
set -u

plik=${1:?Użycie: kontrola-pliku.sh PLIK}

if [ ! -e "$plik" ]; then
  echo "Brak pliku: $plik" >&2
  exit 1
fi

echo "Typ pliku: $(file -b "$plik")"
echo "Rozmiar: $(stat -c %s "$plik") B"

if [ ! -s "$plik" ]; then
  echo "Uwaga: plik jest pusty, to nie dokument Office; wskazania oleid dla niego są niewiarygodne." >&2
fi

raport=$(oleid "$plik" 2>&1) || true
printf '%s\n' "$raport"

if printf '%s\n' "$raport" | /usr/bin/grep -q "Unknown file type"; then
  echo "Uwaga: format nierozpoznany, to nie dokument Office; pole VBA Macros zignoruj." >&2
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `oleid` · danaco-id-0077 · plik `scripts/kontrola-pliku.sh`
