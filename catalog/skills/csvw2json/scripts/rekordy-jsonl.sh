#!/bin/bash
# skill: csvw2json · danaco-id: danaco-id-0120 · program: csvw2json · plik: scripts/rekordy-jsonl.sh
# Zamienia wynik csvw2json na JSON Lines: jeden rekord na wiersz, z polem "tabela" (url tabeli); ostrzeżenia na stderr.
set -euo pipefail
if [ "$#" -ne 1 ]; then
  echo "użycie: rekordy-jsonl.sh METADANE.json | PLIK.csv" >&2
  exit 64
fi
csvw2json "$1" | jq -c '.tables[] | {tabela: .url} as $t | .row[] | $t + .describes[0]'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csvw2json` · danaco-id-0120 · plik `scripts/rekordy-jsonl.sh`
