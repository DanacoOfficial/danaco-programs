#!/usr/bin/env bash
# skill: git-cliff
# danaco-id: danaco-id-0713
# program: git-cliff
# plik: scripts/repo-konwencja.sh
#
# Tworzy repozytorium <katalog> z tagiem v0.1.0 i czterema commitami po nim: "chore: porządki",
# "zmiana bez konwencji", "feat(api)!: nowy format odpowiedzi" i "fix: poprawka zaokrąglenia".
# Użycie: repo-konwencja.sh <katalog>   (katalog nie może istnieć)
set -euo pipefail

cel="${1:?podaj katalog repozytorium}"
[ ! -e "$cel" ] || { echo "katalog $cel już istnieje" >&2; exit 2; }
export GIT_AUTHOR_NAME="Ala Nowak" GIT_AUTHOR_EMAIL="ala@example.com"
export GIT_COMMITTER_NAME="Ala Nowak" GIT_COMMITTER_EMAIL="ala@example.com"
git init -q -b main "$cel"
cd "$cel"
n=0
zatwierdz() { n=$((n + 1)); echo "$n" > plik.txt; git add plik.txt; git commit -q -m "$1"; }
zatwierdz "feat: pierwsza wersja"
git tag v0.1.0
zatwierdz "chore: porządki"
zatwierdz "zmiana bez konwencji"
zatwierdz "feat(api)!: nowy format odpowiedzi"
zatwierdz "fix: poprawka zaokrąglenia"
echo "repozytorium: $PWD (tag v0.1.0 + 4 commity)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `git-cliff` · danaco-id-0713 · plik `scripts/repo-konwencja.sh`
