#!/usr/bin/env bash
# skill: qdrant
# danaco-id: danaco-id-0202
# program: qdrant
# plik: scripts/api.sh
# Wysyła żądanie REST do własnej instancji Qdrant na 127.0.0.1 i wypisuje odpowiedź JSON w jednym wierszu.
# Użycie: api.sh PORT METODA SCIEZKA [TRESC_JSON]
port="${1:?podaj port REST}"
metoda="${2:?podaj metodę HTTP}"
sciezka="${3:?podaj ścieżkę, np. /collections}"
tresc="${4:-}"
adres="http://127.0.0.1:${port}${sciezka}"
if [ -n "$tresc" ]; then
  curl -s -X "$metoda" "$adres" -H 'Content-Type: application/json' -d "$tresc"
else
  curl -s -X "$metoda" "$adres"
fi
echo

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qdrant` · danaco-id-0202 · plik `scripts/api.sh`
