#!/usr/bin/env bash
# skill: pwmigrate
# danaco-id: danaco-id-0196
# program: pwmigrate
# plik: scripts/punkt-startowy.sh
# Wprowadza pwmigrate do istniejącej bazy SQLite: modele z pwiz, migracja initial, fake i podsumowanie (status, diff).
# Użycie: punkt-startowy.sh BAZA.db  (uruchamiaj w katalogu projektu; powstają modele.py i migrations/0001_initial.py)
set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "użycie: punkt-startowy.sh BAZA.db" >&2
    exit 2
fi
baza=$1
[ -f "$baza" ] || { echo "brak pliku bazy: $baza" >&2; exit 1; }
[ -e modele.py ] && { echo "modele.py już istnieje; nie nadpisuję" >&2; exit 1; }
[ -e migrations ] && { echo "katalog migrations już istnieje; nie nadpisuję" >&2; exit 1; }
pwiz -e sqlite -o "$baza" | sed -E "s/^database = SqliteDatabase\(.*\)$/database = SqliteDatabase(None)/" > modele.py
export PYTHONPATH=.
pwmigrate "$baza" initial modele > /dev/null
pwmigrate "$baza" fake
pwmigrate "$baza" status
echo "rozjazd modeli i bazy:"
pwmigrate "$baza" diff modele

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pwmigrate` · danaco-id-0196 · plik `scripts/punkt-startowy.sh`
