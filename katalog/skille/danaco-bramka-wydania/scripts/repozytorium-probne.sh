#!/bin/bash
# skill: danaco-bramka-wydania
# danaco-id: danaco-id-0679
# program: danaco-bramka-wydania
# plik: scripts/repozytorium-probne.sh
# Tworzy repozytorium próbne z planem PLAN.md i plikiem .danaco/wydanie.toml (własny wzorzec
# polecenia wydania „publiko-demo”), żeby sprawdzić program i hook bez prawdziwego wydania.
# Użycie: repozytorium-probne.sh KATALOG [otwarty|zamkniety]
set -euo pipefail
katalog=${1:?podaj katalog}
plan=${2:-otwarty}
mkdir -p "$katalog/.danaco"
cd "$katalog"
git init -q
git config user.email wydanie@przyklad.invalid
git config user.name wydanie
if [ "$plan" = zamkniety ]; then
  printf -- '- [x] moduł faktur\n- [x] dokumentacja\n' > PLAN.md
else
  printf -- '- [x] moduł faktur\n- [ ] dokumentacja\n' > PLAN.md
fi
printf 'plan = "PLAN.md"\npolecenia_wydania = ["\\\\bpubliko-demo\\\\b"]\n' > .danaco/wydanie.toml
git add -A
git commit -qm "Stan próbny"
echo "repozytorium próbne (plan $plan): $katalog"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-bramka-wydania` · danaco-id-0679 · plik `scripts/repozytorium-probne.sh`
