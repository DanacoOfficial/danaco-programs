#!/bin/bash
# skill: csv2rdf · danaco-id: danaco-id-0118 · program: csv2rdf · plik: scripts/csv-do-turtle.sh
# Zamienia CSV na Turtle przez csv2rdf i parser Turtle (wynik csv2rdf z komórkami wielowierszowymi nie jest poprawnym N-Triples).
set -euo pipefail
if [ "$#" -lt 3 ] || [ "$#" -gt 4 ]; then
  echo "użycie: csv-do-turtle.sh PLIK.csv BAZA_ZASOBOW BAZA_WLASCIWOSCI [KLASA]" >&2
  exit 64
fi
plik=$1
klasa=()
[ "$#" -eq 4 ] && klasa=(-c "$4")
trojki=$(mktemp)
trap 'rm -f "$trojki"' EXIT
csv2rdf -b "$2" -p "$3" "${klasa[@]}" "$plik" 2> /dev/null > "$trojki"
/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python -I - "$trojki" <<'PY'
import sys

import rdflib

graf = rdflib.Graph()
graf.parse(sys.argv[1], format="turtle")
sys.stdout.write(graf.serialize(format="turtle"))
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csv2rdf` · danaco-id-0118 · plik `scripts/csv-do-turtle.sh`
