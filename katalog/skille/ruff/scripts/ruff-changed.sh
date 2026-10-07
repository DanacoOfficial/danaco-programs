#!/usr/bin/env bash
# Uruchamia ruff check --fix oraz ruff format tylko na plikach .py zmienionych
# względem gałęzi bazowej (domyślnie main) — szybsze niż pełny skan dużego repo
# i ogranicza diff do plików faktycznie dotkniętych zmianą.
# Użycie: ruff-changed.sh [GAŁĄŹ_BAZOWA]
set -euo pipefail
BAZA="${1:-main}"
PLIKI=$(git diff --name-only --diff-filter=ACMR "${BAZA}...HEAD" -- '*.py' || true)
if [ -z "$PLIKI" ]; then
  echo "Brak zmienionych plikow .py wzgledem ${BAZA}."
  exit 0
fi
echo "$PLIKI" | xargs -r ruff check --fix
echo "$PLIKI" | xargs -r ruff format
echo "$PLIKI" | xargs -r git diff --stat
