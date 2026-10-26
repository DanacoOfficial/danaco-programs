#!/bin/sh
# skill: meilisearch
# danaco-id: danaco-id-0150
# program: meilisearch
# plik: scripts/czekaj-na-zadanie.sh
# Odpytuje GET /tasks/UID do stanu końcowego i wypisuje „succeeded” albo „failed KOD_BŁĘDU”.
# Odpowiedź 202 przy zapisie oznacza tylko przyjęcie zadania do kolejki. Klucz z pliku, nie z argumentu.
# Użycie: czekaj-na-zadanie.sh ADRES PLIK_KLUCZA UID [LIMIT_S]
set -e
adres="$1"
klucz="$(cat "$2")"
uid="$3"
limit="${4:-60}"
koniec=$(( $(date +%s) + limit ))
while [ "$(date +%s)" -le "$koniec" ]; do
  stan=$(curl -fs --noproxy '*' -H "Authorization: Bearer $klucz" "$adres/tasks/$uid" | python3 -c \
    'import json, sys; d = json.load(sys.stdin); print(d["status"], (d.get("error") or {}).get("code", ""))')
  case "$stan" in
    succeeded*|failed*|canceled*)
      echo "$stan" | sed 's/ $//'
      exit 0
      ;;
  esac
  sleep 0.3
done
echo "czekaj-na-zadanie.sh: zadanie $uid nie skończyło się w $limit s" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `meilisearch` · danaco-id-0150 · plik `scripts/czekaj-na-zadanie.sh`
