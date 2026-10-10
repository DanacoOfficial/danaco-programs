#!/bin/sh
# skill: meilisearch
# danaco-id: danaco-id-0150
# program: meilisearch
# plik: scripts/kontrola-trafnosci.sh
# Zestaw kontrolny trafności: plik TSV „fraza<TAB>oczekiwane id na 1. miejscu” („-” = brak wyników).
# Wypisuje OK albo ŹLE dla każdej frazy; kod 1, gdy choć jedna fraza nie przeszła.
# Użycie: kontrola-trafnosci.sh ADRES PLIK_KLUCZA INDEKS ZAPYTANIA.tsv
set -e
adres="$1"
klucz="$(cat "$2")"
indeks="$3"
bledy=0
while IFS="$(printf '\t')" read -r fraza oczekiwane; do
  [ -z "$fraza" ] && continue
  pierwszy=$(printf '%s' "$fraza" | python3 -c \
    'import json, sys; print(json.dumps({"q": sys.stdin.read(), "limit": 1, "attributesToRetrieve": ["id"]}))' \
    | curl -fs --noproxy '*' -X POST "$adres/indexes/$indeks/search" -H "Authorization: Bearer $klucz" \
      -H 'Content-Type: application/json' --data-binary @- \
    | python3 -c 'import json, sys; h = json.load(sys.stdin)["hits"]; print(h[0]["id"] if h else "-")')
  if [ "$pierwszy" = "$oczekiwane" ]; then
    echo "OK   $fraza"
  else
    echo "ŹLE  $fraza -> $pierwszy (oczekiwano $oczekiwane)"
    bledy=$((bledy + 1))
  fi
done < "$4"
[ "$bledy" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `meilisearch` · danaco-id-0150 · plik `scripts/kontrola-trafnosci.sh`
