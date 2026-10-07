#!/usr/bin/env bash
# skill: stat
# danaco-id: danaco-id-0342
# program: stat
# plik: scripts/metadane.sh
# Wypisuje tabelę metadanych plików: prawa, właściciel, rozmiar, liczba dowiązań, czas modyfikacji w sekundach od epoki
# i w zapisie czytelnym, typ i nazwa. Dla nieistniejącego pliku wypisuje błąd i kończy się kodem 1.
# Użycie: metadane.sh PLIK [PLIK ...]
if [ "$#" -eq 0 ]; then
  echo "BŁĄD: podaj co najmniej jeden plik" >&2
  exit 2
fi
kod=0
echo "prawa wlasciciel rozmiar dowiazania mtime_epoka mtime typ nazwa"
for plik in "$@"; do
  if ! stat --printf '%a %U:%G %s %h %Y %y %F %n\n' -- "$plik" 2> /dev/null; then
    echo "BŁĄD: nie można odczytać metadanych: ${plik}" >&2
    kod=1
  fi
done
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `stat` · danaco-id-0342 · plik `scripts/metadane.sh`
