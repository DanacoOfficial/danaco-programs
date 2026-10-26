#!/usr/bin/env bash
# skill: typesense-server · danaco-id: danaco-id-0228 · program: typesense-server · plik: scripts/dane-wzorcowe.sh
# Tworzy w bieżącym katalogu schemat kolekcji produktów (schemat.json) i cztery produkty z polskimi nazwami
# oraz wektorami 3D (produkty.jsonl) — wspólne dane przepisów i prób trafności.
set -euo pipefail
cat > schemat.json <<'JSON'
{"name": "produkty", "default_sorting_field": "cena",
 "fields": [{"name": "nazwa", "type": "string"},
            {"name": "kategoria", "type": "string", "facet": true},
            {"name": "cena", "type": "float"},
            {"name": "wektor", "type": "float[]", "num_dim": 3, "optional": true}]}
JSON
cat > produkty.jsonl <<'JSONL'
{"id": "1", "nazwa": "Krzesło dębowe", "kategoria": "Krzesła", "cena": 349, "wektor": [0.9, 0.1, 0]}
{"id": "2", "nazwa": "Stół jesionowy", "kategoria": "Stoły", "cena": 1299, "wektor": [0.1, 0.9, 0]}
{"id": "3", "nazwa": "Krzesło łazienkowe", "kategoria": "Krzesła", "cena": 199, "wektor": [0.8, 0.2, 0.1]}
{"id": "4", "nazwa": "Półka ścienna", "kategoria": "Półki", "cena": 89, "wektor": [0, 0.1, 0.9]}
JSONL
echo "schemat.json i produkty.jsonl gotowe"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `typesense-server` · danaco-id-0228 · plik `scripts/dane-wzorcowe.sh`
