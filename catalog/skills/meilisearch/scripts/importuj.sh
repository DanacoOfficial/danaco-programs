#!/bin/sh
# skill: meilisearch
# danaco-id: danaco-id-0150
# program: meilisearch
# plik: scripts/importuj.sh
# Wysyła dokumenty JSON do indeksu (klucz główny id) i czeka na koniec zadania; wypisuje stan zadania.
# Użycie: importuj.sh ADRES PLIK_KLUCZA INDEKS PLIK.json
set -e
adres="$1"
indeks="$3"
uid=$(curl -fs --noproxy '*' -X POST "$adres/indexes/$indeks/documents?primaryKey=id" \
  -H "Authorization: Bearer $(cat "$2")" -H 'Content-Type: application/json' --data-binary @"$4" \
  | python3 -c 'import json, sys; print(json.load(sys.stdin)["taskUid"])')
sh "$(dirname "$0")/czekaj-na-zadanie.sh" "$adres" "$2" "$uid"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `meilisearch` · danaco-id-0150 · plik `scripts/importuj.sh`
