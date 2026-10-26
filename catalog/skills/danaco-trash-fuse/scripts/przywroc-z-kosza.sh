#!/bin/bash
# skill: danaco-trash-fuse
# danaco-id: danaco-id-0096
# program: danaco-trash-fuse
# plik: scripts/przywroc-z-kosza.sh
# Użycie: bash przywroc-z-kosza.sh KATALOG_KOSZA NAZWA CEL
# Przywraca z kosza najnowszy wpis o nazwie NAZWA (wpis ma postać ZNACZNIK_NAZWA) pod ścieżkę CEL.
# Nie nadpisuje istniejącego pliku: gdy CEL istnieje, kończy się kodem 3 bez zmian.
set -eu

kosz="${1:?podaj katalog kosza}"
nazwa="${2:?podaj nazwe skasowanego pliku}"
cel="${3:?podaj sciezke docelowa}"

[ -d "$kosz" ] || { echo "brak katalogu kosza: $kosz" >&2; exit 2; }
[ ! -e "$cel" ] || { echo "cel istnieje, nie nadpisuje: $cel" >&2; exit 3; }

najnowszy=$(find "$kosz" -name "*_${nazwa}" -printf '%f\t%p\n' | sort | tail -n 1 | cut -f2-)
[ -n "$najnowszy" ] || { echo "w koszu nie ma wpisu dla: $nazwa" >&2; exit 4; }

mv -n "$najnowszy" "$cel"
echo "przywrocono: $najnowszy -> $cel"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-trash-fuse` · danaco-id-0096 · plik `scripts/przywroc-z-kosza.sh`
