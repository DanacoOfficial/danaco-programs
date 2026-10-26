#!/usr/bin/env bash
# skill: typesense-server · danaco-id: danaco-id-0228 · program: typesense-server · plik: scripts/kolekcja-wzorcowa.sh
# Uruchamia tymczasową instancję (typesense.sh start), zapisuje nagłówek z kluczem do naglowek.txt (0600)
# i zakłada kolekcję „produkty” z danymi wzorcowymi. Wczytaj: . kolekcja-wzorcowa.sh — ustawia TS_URL.
# Zakończenie: bash typesense.sh stop.
tu=$(dirname "${BASH_SOURCE[0]}")
bash "$tu/typesense.sh" start > /dev/null && . ./ts.env
bash "$tu/dane-wzorcowe.sh" > /dev/null
(umask 077; printf 'X-TYPESENSE-API-KEY: %s\n' "$(cat ts.klucz)" > naglowek.txt)
curl -sf -X POST "$TS_URL/collections" -H @naglowek.txt -H 'Content-Type: application/json' -d @schemat.json > /dev/null
curl -sf -X POST "$TS_URL/collections/produkty/documents/import" -H @naglowek.txt --data-binary @produkty.jsonl \
  | grep -c '"success":true' | xargs printf 'kolekcja produkty: %s dokumentów\n'
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `typesense-server` · danaco-id-0228 · plik `scripts/kolekcja-wzorcowa.sh`
