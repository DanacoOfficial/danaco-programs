#!/usr/bin/env bash
# Sprawdza tylko pliki zmienione względem danej gałęzi bazowej (domyślnie main) —
# szybciej niż skan całego repo i nie zgłasza starych literówek w niezmienionych plikach.
# Użycie: typos-diff-branch.sh [GAŁĄŹ_BAZOWA]
set -euo pipefail
BAZA="${1:-main}"
git diff --name-only --diff-filter=ACMR "${BAZA}...HEAD" | typos --file-list -
