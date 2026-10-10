#!/usr/bin/env bash
# skill: zoekt-merge-index
# danaco-id: danaco-id-0928
# program: zoekt-merge-index
# plik: scripts/shardy-probne.sh
#
# Tworzy w bieżącym katalogu dwa małe repozytoria git (alfa, beta), każde z jednym plikiem
# Pythona, i indeksuje je przez zoekt-git-index do katalogu <indeks> — dwa osobne shardy v16.
# Użycie: shardy-probne.sh <indeks>
set -euo pipefail

indeks="${1:?podaj katalog indeksu}"
export GIT_AUTHOR_NAME="Ala Nowak" GIT_AUTHOR_EMAIL="ala@example.com"
export GIT_COMMITTER_NAME="Ala Nowak" GIT_COMMITTER_EMAIL="ala@example.com"
for nazwa in alfa beta; do
  git init -q -b main "$nazwa"
  printf 'def %s():\n    pass\n' "$nazwa" > "$nazwa/$nazwa.py"
  git -C "$nazwa" add -A
  git -C "$nazwa" commit -q -m "$nazwa"
  zoekt-git-index -index "$indeks" "$nazwa" 2>/dev/null
done
ls "$indeks"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zoekt-merge-index` · danaco-id-0928 · plik `scripts/shardy-probne.sh`
