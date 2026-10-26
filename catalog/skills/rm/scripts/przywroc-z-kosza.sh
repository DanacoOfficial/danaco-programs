#!/bin/sh
# skill: rm
# danaco-id: danaco-id-0336
# program: rm
# plik: scripts/przywroc-z-kosza.sh
# Użycie: przywroc-z-kosza.sh ŚCIEŻKA_PIERWOTNA
# Przywraca z kosza /danaco-nexus/danaco-trash najnowszy wpis usuniętego pliku lub katalogu na jego pierwotne miejsce.
# Odmawia, gdy w miejscu docelowym istnieje już plik o tej nazwie, żeby go nie nadpisać.
set -e
sciezka="$(realpath -m "$1")"
katalog="$(dirname "$sciezka")"
nazwa="$(basename "$sciezka")"
wpis="$(ls -d /danaco-nexus/danaco-trash"$katalog"/*_"$nazwa" 2>/dev/null | sort | tail -1)"
if [ -z "$wpis" ]; then
  echo "brak wpisu w koszu dla $sciezka" >&2
  exit 1
fi
if [ -e "$sciezka" ]; then
  echo "cel już istnieje: $sciezka" >&2
  exit 1
fi
mv -n "$wpis" "$sciezka"
echo "przywrócono: $sciezka"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rm` · danaco-id-0336 · plik `scripts/przywroc-z-kosza.sh`
