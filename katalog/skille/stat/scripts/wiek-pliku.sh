#!/usr/bin/env bash
# skill: stat
# danaco-id: danaco-id-0342
# program: stat
# plik: scripts/wiek-pliku.sh
# Podaje wiek pliku (czas od ostatniej modyfikacji) w sekundach i sprawdza, czy jest młodszy niż limit.
# Użycie: wiek-pliku.sh PLIK [LIMIT_SEKUND] ; z limitem kod 0, gdy plik młodszy lub równy limitowi, 1 gdy starszy
plik="${1:?podaj plik}"
limit="${2-}"
mtime="$(stat -c %Y -- "$plik")" || exit 2
teraz="$(date +%s)"
wiek=$((teraz - mtime))
echo "wiek: ${wiek} s"
if [ -n "$limit" ]; then
  if [ "$wiek" -le "$limit" ]; then
    echo "młodszy niż limit ${limit} s"
  else
    echo "starszy niż limit ${limit} s"
    exit 1
  fi
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `stat` · danaco-id-0342 · plik `scripts/wiek-pliku.sh`
