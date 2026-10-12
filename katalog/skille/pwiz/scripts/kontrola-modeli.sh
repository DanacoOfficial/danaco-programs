#!/usr/bin/env bash
# skill: pwiz
# danaco-id: danaco-id-0195
# program: pwiz
# plik: scripts/kontrola-modeli.sh
# Generuje modele z bazy SQLite i wypisuje miejsca wymagające decyzji: UnknownField, tabele bez klucza głównego, sqlite_sequence.
# Użycie: kontrola-modeli.sh BAZA.db
set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "użycie: kontrola-modeli.sh BAZA.db" >&2
    exit 2
fi
[ -f "$1" ] || { echo "brak pliku bazy: $1" >&2; exit 1; }
modele=$(pwiz -e sqlite -o "$1")
echo "modele: $(grep -c '^class .*(BaseModel):' <<< "$modele")"
echo "pola o nieznanym typie:"
awk '/^class /{klasa=$2} /UnknownField\(/ && /# /{sub(/^ +/, ""); print "  " klasa " " $0}' <<< "$modele" | sed 's/(BaseModel)://' || true
echo "tabele bez klucza głównego:"
awk '/^class /{klasa=$2} /primary_key = False/{print "  " klasa}' <<< "$modele" | sed 's/(BaseModel)://' || true
if grep -q "table_name = 'sqlite_sequence'" <<< "$modele"; then
    echo "uwaga: tabela systemowa sqlite_sequence (AUTOINCREMENT) trafiła do modeli; pomiń ją przez -t albo usuń klasę"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pwiz` · danaco-id-0195 · plik `scripts/kontrola-modeli.sh`
