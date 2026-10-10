#!/usr/bin/env bash
# skill: danaco-rejestr
# danaco-id: danaco-id-1240
# program: danaco-rejestr
# plik: scripts/kopia-katalogu.sh
# Tworzy roboczą kopię rejestru katalogu programów (wpis.py, indeksy, schemat, rejestr/) do bezpiecznych prób zapisu.
# Użycie: kopia-katalogu.sh KATALOG_DOCELOWY; potem: "$PYTHON" KATALOG_DOCELOWY/wpis.py <polecenie> ...
# Kopia ma ok. 3,5 MB; wpis.py zapisuje zawsze w katalogu, w którym leży, więc prawdziwy rejestr zostaje nietknięty.
set -euo pipefail
cel="${1:?podaj katalog docelowy kopii}"
zrodlo=/danaco-nexus/danaco-programs/katalog
mkdir -p "$cel"
for plik in wpis.py indeksy.py zbuduj_indeks.py schemat-rejestru.json aliasy.json dzialy.json indeksy.json; do
  cp "$zrodlo/$plik" "$cel/"
done
cp -r "$zrodlo/rejestr" "$cel/"
echo "kopia rejestru: $cel"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-rejestr` · danaco-id-1240 · plik `scripts/kopia-katalogu.sh`
