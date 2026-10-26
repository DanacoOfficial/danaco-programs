#!/usr/bin/env bash
# skill: zoekt-webserver
# danaco-id: danaco-id-0929
# program: zoekt-webserver
# plik: scripts/indeks-probny.sh
#
# Tworzy w bieżącym katalogu repozytorium git sklep (vat.py z funkcją oblicz_vat) i indeksuje je
# przez zoekt-git-index do katalogu <indeks> — materiał do prób serwera wyszukiwania.
# Użycie: indeks-probny.sh <indeks>
set -euo pipefail

indeks="${1:?podaj katalog indeksu}"
export GIT_AUTHOR_NAME="Ala Nowak" GIT_AUTHOR_EMAIL="ala@example.com"
export GIT_COMMITTER_NAME="Ala Nowak" GIT_COMMITTER_EMAIL="ala@example.com"
git init -q -b main sklep
printf 'def oblicz_vat(k):\n    return k * 0.23\n' > sklep/vat.py
git -C sklep add -A
git -C sklep commit -q -m "vat"
zoekt-git-index -index "$indeks" sklep 2>/dev/null
ls "$indeks"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zoekt-webserver` · danaco-id-0929 · plik `scripts/indeks-probny.sh`
