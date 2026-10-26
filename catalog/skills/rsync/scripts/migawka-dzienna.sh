#!/bin/sh
# skill: rsync
# danaco-id: danaco-id-0337
# program: rsync
# plik: scripts/migawka-dzienna.sh
#
# Tworzy migawkę katalogu w podkatalogu o nazwie daty. Niezmienione pliki są twardymi dowiązaniami do najnowszej
# wcześniejszej migawki (opcja --link-dest). Migawki muszą leżeć na jednym systemie plików.
# Wypisuje migawka-utworzona oraz datę. Użycie: migawka-dzienna.sh ZRODLO KATALOG_MIGAWEK [DATA]

if [ "$#" -lt 2 ]; then
  echo "Użycie: migawka-dzienna.sh ZRODLO KATALOG_MIGAWEK [DATA]" >&2
  exit 64
fi

zrodlo="${1%/}/"
mkdir -p "$2"
baza=$(CDPATH= cd -- "$2" && pwd)
data="${3:-$(date +%F)}"

poprzednia=$(ls -1 "$baza" | sort | awk -v dzien="$data" '$0 < dzien' | tail -n 1)

if [ -n "$poprzednia" ]; then
  rsync -a --delete --link-dest="$baza/$poprzednia" "$zrodlo" "$baza/$data/"
else
  rsync -a --delete "$zrodlo" "$baza/$data/"
fi

echo "migawka-utworzona $data"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rsync` · danaco-id-0337 · plik `scripts/migawka-dzienna.sh`
