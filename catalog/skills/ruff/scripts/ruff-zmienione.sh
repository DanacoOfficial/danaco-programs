#!/usr/bin/env bash
# skill: ruff
# danaco-id: danaco-id-0856
# program: ruff
# plik: scripts/ruff-zmienione.sh
# Użycie: ruff-zmienione.sh [GAŁĄŹ_BAZOWA]   (domyślnie main)
# Poprawia i formatuje tylko pliki .py zmienione względem gałęzi bazowej; diff ogranicza się do dotkniętych plików.
set -euo pipefail
baza="${1:-main}"
mapfile -t pliki < <(git diff --name-only --diff-filter=ACMR "${baza}...HEAD" -- '*.py')
mapfile -t -O "${#pliki[@]}" pliki < <(git diff --name-only --diff-filter=ACMR -- '*.py')
if [ "${#pliki[@]}" -eq 0 ]; then
  echo "brak zmienionych plików .py względem ${baza}"
  exit 0
fi
mapfile -t pliki < <(printf '%s\n' "${pliki[@]}" | sort -u)
ruff check --force-exclude --fix "${pliki[@]}"
ruff format --force-exclude "${pliki[@]}"
git diff --stat -- "${pliki[@]}"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ruff` · danaco-id-0856 · plik `scripts/ruff-zmienione.sh`
