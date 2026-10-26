#!/usr/bin/env bash
# skill: danaco-registry
# danaco-id: danaco-id-1240
# program: danaco-registry
# plik: scripts/kopia-katalogu.sh
# Tworzy roboczą kopię rejestru katalogu programów (entry.py, indeksy, schemat, registry/) do bezpiecznych prób zapisu.
# Użycie: kopia-katalogu.sh KATALOG_DOCELOWY; potem: "$PYTHON" KATALOG_DOCELOWY/entry.py <polecenie> ...
# Kopia ma ok. 3,5 MB; entry.py zapisuje zawsze w katalogu, w którym leży, więc prawdziwy rejestr zostaje nietknięty.
set -euo pipefail
cel="${1:?podaj katalog docelowy kopii}"
zrodlo=/danaco-nexus/danaco-programs/catalog
mkdir -p "$cel"
for plik in entry.py indexes.py build_index.py registry-schema.json aliases.json categories.json indexes.json; do
  cp "$zrodlo/$plik" "$cel/"
done
cp -r "$zrodlo/rejestr" "$cel/"
echo "kopia rejestru: $cel"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-registry` · danaco-id-1240 · plik `scripts/kopia-katalogu.sh`
