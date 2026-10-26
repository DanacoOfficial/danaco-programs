#!/bin/bash
# skill: danaco-trash-fuse
# danaco-id: danaco-id-0096
# program: danaco-trash-fuse
# plik: scripts/przygotuj-uklad-kosza.sh
# Użycie: bash przygotuj-uklad-kosza.sh [KATALOG_ROBOCZY]
# Tworzy próbny układ źródła i kosza wymagany przez warstwę kosza: katalogi projektu i poza-projektami w koszu.
# Sprawdza, czy źródło i kosz leżą na tym samym urządzeniu, bo przeniesienie do kosza to rename(2).
set -eu

korzen="${1:-.}"
mkdir -p "$korzen/zrodlo/projekt-a/pod" "$korzen/kosz/projekt-a" "$korzen/kosz/poza-projektami"
echo test > "$korzen/zrodlo/projekt-a/plik.txt"

dysk_zrodla=$(stat -c %d "$korzen/zrodlo")
dysk_kosza=$(stat -c %d "$korzen/kosz")
if [ "$dysk_zrodla" != "$dysk_kosza" ]; then
    echo "rozne-dyski: przeniesienie do kosza zakonczyloby sie bledem EXDEV" >&2
    exit 1
fi
echo ten-sam-dysk

if [ -d "$korzen/kosz/poza-projektami" ]; then
    echo poza-projektami-istnieje
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-trash-fuse` · danaco-id-0096 · plik `scripts/przygotuj-uklad-kosza.sh`
