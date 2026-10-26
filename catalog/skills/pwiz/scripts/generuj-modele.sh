#!/usr/bin/env bash
# skill: pwiz
# danaco-id: danaco-id-0195
# program: pwiz
# plik: scripts/generuj-modele.sh
# Generuje modele Peewee z bazy SQLite i zastępuje zaszytą ścieżkę bazy odroczoną (SqliteDatabase(None)).
# Użycie: generuj-modele.sh BAZA.db WYNIK.py [tabele,po,przecinku]
set -euo pipefail

if [ "$#" -lt 2 ]; then
    echo "użycie: generuj-modele.sh BAZA.db WYNIK.py [tabele]" >&2
    exit 2
fi
baza=$1
wynik=$2
tabele=${3:-}
[ -f "$baza" ] || { echo "brak pliku bazy: $baza" >&2; exit 1; }

opcje=(-e sqlite -o -v)
[ -n "$tabele" ] && opcje+=(-t "$tabele")
pwiz "${opcje[@]}" "$baza" | sed -E "s/^database = SqliteDatabase\(.*\)$/database = SqliteDatabase(None)/" > "$wynik"
grep -q '^database = SqliteDatabase(None)$' "$wynik" || { echo "nie podmieniono ścieżki bazy w $wynik" >&2; exit 1; }
echo "zapisano $wynik; przed użyciem: modele.database.init('$baza', pragmas={'foreign_keys': 1})"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pwiz` · danaco-id-0195 · plik `scripts/generuj-modele.sh`
