#!/usr/bin/env bash
# skill: touch
# danaco-id: danaco-id-0353
# program: touch
# plik: scripts/ustaw-czas.sh
# Ustawia czas modyfikacji istniejącego pliku na podaną datę i sprawdza wynik przez stat. Nie tworzy nowych plików (touch -c).
# Użycie: ustaw-czas.sh PLIK "RRRR-MM-DD GG:MM" [STREFA] ; domyślna strefa UTC
plik="${1:?podaj plik}"
data="${2:?podaj datę, np. \"2026-09-01 12:00\"}"
strefa="${3:-UTC}"
[ -e "$plik" ] || { echo "BŁĄD: plik $plik nie istnieje (touch -c nie tworzy plików)" >&2; exit 1; }
TZ="$strefa" touch -c -m -d "$data" -- "$plik" || exit 1
echo "mtime: $(TZ="$strefa" stat -c %y -- "$plik")"
echo "epoka: $(stat -c %Y -- "$plik")"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `touch` · danaco-id-0353 · plik `scripts/ustaw-czas.sh`
