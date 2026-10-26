#!/bin/sh
# skill: qsv
# danaco-id: danaco-id-0204
# program: qsv
# plik: scripts/raport-jakosci.sh
#
# Raport jakości pliku CSV przed przekazaniem dalej: nagłówki, liczba wierszy, zgodność z RFC4180,
# statystyki rozszerzone i liczba duplikatów całych wierszy.
# Użycie: raport-jakosci.sh PLIK.csv
set -u

if [ "$#" -ne 1 ]; then
  echo "użycie: raport-jakosci.sh PLIK.csv" >&2
  exit 2
fi

plik=$1

echo "=== Struktura ==="
qsv headers "$plik"
qsv count "$plik"

echo "=== Spójność ==="
qsv validate "$plik"

echo "=== Statystyki ==="
qsv stats --everything "$plik"

echo "=== Duplikaty ==="
oryginalnie=$(qsv count "$plik")
po_deduplikacji=$(qsv sort "$plik" | qsv dedup - | qsv count -)
echo "Wierszy oryginalnie: $oryginalnie, po deduplikacji: $po_deduplikacji"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qsv` · danaco-id-0204 · plik `scripts/raport-jakosci.sh`
