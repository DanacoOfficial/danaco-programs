#!/usr/bin/env bash
# skill: zoekt-git-index
# danaco-id: danaco-id-0926
# program: zoekt-git-index
# plik: scripts/repo-dwie-galezie.sh
#
# Tworzy repozytorium próbne <katalog>: gałąź main z vat.py (funkcja oblicz_vat, klasa Kalkulator),
# gałąź dev z dodatkowym rabat.py oraz niezatwierdzony plik roboczy.py w katalogu roboczym main.
# Użycie: repo-dwie-galezie.sh <katalog>   (katalog nie może istnieć)
set -euo pipefail

cel="${1:?podaj katalog repozytorium}"
[ ! -e "$cel" ] || { echo "katalog $cel już istnieje" >&2; exit 2; }
export GIT_AUTHOR_NAME="Ala Nowak" GIT_AUTHOR_EMAIL="ala@example.com"
export GIT_COMMITTER_NAME="Ala Nowak" GIT_COMMITTER_EMAIL="ala@example.com"
git init -q -b main "$cel"
cd "$cel"
printf 'def oblicz_vat(k):\n    return k * 0.23\n\n\nclass Kalkulator:\n    pass\n' > vat.py
git add -A && git commit -q -m "vat"
git checkout -q -b dev
printf 'def rabat(k):\n    return k\n' > rabat.py
git add -A && git commit -q -m "rabat"
git checkout -q main
printf 'def roboczy():\n    pass\n' > roboczy.py
echo "repozytorium próbne: $PWD (main, dev)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zoekt-git-index` · danaco-id-0926 · plik `scripts/repo-dwie-galezie.sh`
