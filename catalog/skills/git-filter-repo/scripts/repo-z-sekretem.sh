#!/usr/bin/env bash
# skill: git-filter-repo
# danaco-id: danaco-id-0714
# program: git-filter-repo
# plik: scripts/repo-z-sekretem.sh
#
# Tworzy repozytorium próbne <katalog> z trzema commitami: src/a.py, src/sekret.env z kluczem
# sk-abc123xyz, docs/readme.md, plik dane.bin (200 KB) dodany w drugim i usunięty w trzecim commicie.
# Służy wyłącznie jako źródło świeżych klonów do prób przepisywania historii.
# Użycie: repo-z-sekretem.sh <katalog>   (katalog nie może istnieć)
set -euo pipefail

cel="${1:?podaj katalog docelowy}"
[ ! -e "$cel" ] || { echo "katalog $cel już istnieje" >&2; exit 2; }
export GIT_AUTHOR_NAME="Ala Nowak" GIT_AUTHOR_EMAIL="ala@example.com"
export GIT_COMMITTER_NAME="Ala Nowak" GIT_COMMITTER_EMAIL="ala@example.com"

git init -q -b main "$cel"
cd "$cel"
mkdir -p src docs
echo 'print(1)' > src/a.py
echo 'TAJNY_KLUCZ=sk-abc123xyz' > src/sekret.env
echo '# opis projektu' > docs/readme.md
git add -A
git commit -q -m "start"
head -c 200000 /dev/urandom > dane.bin
git add dane.bin
git commit -q -m "dane pomiarowe"
git rm -q dane.bin
echo 'print(2)' >> src/a.py
git commit -q -a -m "usun dane, popraw a.py"
echo "gotowe: $(git rev-list --count HEAD) commity w $PWD"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `git-filter-repo` · danaco-id-0714 · plik `scripts/repo-z-sekretem.sh`
