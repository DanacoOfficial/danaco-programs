#!/usr/bin/env bash
# skill: diff-cover
# danaco-id: danaco-id-1013
# program: diff-cover
# plik: scripts/repo-probne.sh
# Zakłada w KATALOG repozytorium git: gałąź main z przetestowaną funkcją dodaj(),
# gałąź zmiana z nową funkcją mnoz() bez testu; zbiera pokrycie (coverage.xml i cov.lcov).
# Użycie: repo-probne.sh KATALOG
set -euo pipefail
katalog=${1:?Użycie: repo-probne.sh KATALOG}
mkdir -p "$katalog"
cd "$katalog"
git init -q -b main
git config user.email proba@danaco.invalid
git config user.name proba
printf 'def dodaj(a, b):\n    return a + b\n' > modul.py
printf 'from modul import dodaj\n\n\ndef test_dodaj():\n    assert dodaj(2, 3) == 5\n' > test_modul.py
printf '.coverage\ncoverage.xml\ncov.lcov\n' > .gitignore
git add . && git commit -qm "dodaj z testem"
git checkout -qb zmiana
printf '\n\ndef mnoz(a, b):\n    return a * b\n' >> modul.py
git commit -qam "mnoz bez testu"
coverage run -m pytest -q -p no:cacheprovider > /dev/null 2>&1
coverage xml -q
coverage lcov -q -o cov.lcov
echo "$katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `diff-cover` · danaco-id-1013 · plik `scripts/repo-probne.sh`
