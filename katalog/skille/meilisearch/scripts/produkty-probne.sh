#!/bin/sh
# skill: meilisearch
# danaco-id: danaco-id-0150
# program: meilisearch
# plik: scripts/produkty-probne.sh
# Zapisuje katalog próbny (6 produktów z polskimi nazwami, kodami SKU, cenami i kategoriami) do pliku JSON.
# Użycie: produkty-probne.sh PLIK.json
set -e
if [ -z "$1" ]; then
  echo "użycie: produkty-probne.sh PLIK.json" >&2
  exit 64
fi
cat > "$1" <<'JSON'
[
  {"id": 1, "nazwa": "Kubek ceramiczny Łódź", "opis": "Biały kubek z motywem Łodzi, 300 ml", "kategoria": "kubki", "cena": 39.99, "sku": "KUB-300-LDZ"},
  {"id": 2, "nazwa": "Kubki termiczne stalowe", "opis": "Zestaw dwóch kubków termicznych", "kategoria": "kubki", "cena": 89.0, "sku": "KUB-TERM-2"},
  {"id": 3, "nazwa": "Torba bawełniana Kraków", "opis": "Torba z bawełny organicznej", "kategoria": "torby", "cena": 29.5, "sku": "TOR-KRK"},
  {"id": 4, "nazwa": "Notes w kratkę", "opis": "Notes A5, 96 kartek", "kategoria": "papier", "cena": 12.0, "sku": "NOT-A5"},
  {"id": 5, "nazwa": "Żółty kubek emaliowany", "opis": "Kubek turystyczny z emalią", "kategoria": "kubki", "cena": 19.9, "sku": "KUB-EMAL"},
  {"id": 6, "nazwa": "Magnes Wrocław", "opis": "Magnes na lodówkę z panoramą Wrocławia", "kategoria": "pamiatki", "cena": 9.99, "sku": "MAG-WRO"}
]
JSON

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `meilisearch` · danaco-id-0150 · plik `scripts/produkty-probne.sh`
