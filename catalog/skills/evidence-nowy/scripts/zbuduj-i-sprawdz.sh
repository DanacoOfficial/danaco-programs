#!/bin/bash
# skill: evidence-nowy
# danaco-id: danaco-id-0131
# program: evidence-nowy
# plik: scripts/zbuduj-i-sprawdz.sh
# Użycie: bash zbuduj-i-sprawdz.sh KATALOG_PROJEKTU [WYNIKI=kontrola]
# Jedna kontrola po edycji stron: źródła, budowa z logiem, kontrola logu, lang="pl" w wygenerowanym HTML (Evidence wpisuje
# en), zrzuty w 375 i 1280 px z pomiarem (kontrola-raportu.mjs). Kod wyjścia 0 tylko, gdy wszystko czyste.
set -u
projekt="${1:?podaj katalog projektu Evidence}"
wyniki="${2:-kontrola}"
skrypty="$(cd "$(dirname "$0")" && pwd)"
cd "$projekt" || exit 2
npm run sources 2>&1 | tail -3
npm run build 2>&1 | tee build.log | tail -2
bash "$skrypty/sprawdz-log-budowy.sh" build.log || exit 1
find build -name '*.html' -exec sed -i 's/<html lang="en"/<html lang="pl"/' {} +
node "$skrypty/kontrola-raportu.mjs" build "$wyniki"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `evidence-nowy` · danaco-id-0131 · plik `scripts/zbuduj-i-sprawdz.sh`
