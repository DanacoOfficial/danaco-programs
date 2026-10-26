#!/usr/bin/env bash
# skill: zoekt-archive-index
# danaco-id: danaco-id-0925
# program: zoekt-archive-index
# plik: scripts/archiwum-wydania.sh
#
# Tworzy archiwum wydania <plik.tar.gz> w układzie archiwów GitHuba (wszystkie ścieżki pod
# katalogiem sklep-1.0/) z repozytorium próbnego: vat.py z funkcją oblicz_vat i klasą Kalkulator
# oraz README.md. Wypisuje skrót commita, z którego powstało archiwum.
# Użycie: archiwum-wydania.sh <plik.tar.gz>
set -euo pipefail

wynik="$(realpath -m "${1:?podaj plik archiwum}")"
repo="$(mktemp -d "${TMPDIR:-/tmp}/repo-wydania.XXXXXX")"
export GIT_AUTHOR_NAME="Ala Nowak" GIT_AUTHOR_EMAIL="ala@example.com"
export GIT_COMMITTER_NAME="Ala Nowak" GIT_COMMITTER_EMAIL="ala@example.com"
git init -q -b main "$repo"
printf 'def oblicz_vat(k):\n    return k * 0.23\n\n\nclass Kalkulator:\n    pass\n' > "$repo/vat.py"
printf '# Sklep\n' > "$repo/README.md"
git -C "$repo" add -A && git -C "$repo" commit -q -m "wydanie 1.0"
git -C "$repo" archive --format=tar.gz --prefix=sklep-1.0/ -o "$wynik" HEAD
git -C "$repo" rev-parse HEAD
rm -rf "$repo"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zoekt-archive-index` · danaco-id-0925 · plik `scripts/archiwum-wydania.sh`
