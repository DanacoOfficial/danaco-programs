#!/usr/bin/env bash
# skill: git-lfs
# danaco-id: danaco-id-0715
# program: git-lfs
# plik: scripts/repo-lfs.sh
#
# Tworzy repozytorium próbne <katalog> z włączonym LFS (git lfs install --local), śledzeniem *.psd
# i *.mp4 oraz jednym commitem: okladka.psd (300 KB), film.mp4 (500 KB) w LFS i opis.txt w gicie.
# Treść LFS leży w <katalog>/.git/lfs/objects, więc klon przez file:// pobiera ją bez serwera.
# Użycie: repo-lfs.sh <katalog>   (katalog nie może istnieć)
set -euo pipefail

cel="${1:?podaj katalog docelowy}"
[ ! -e "$cel" ] || { echo "katalog $cel już istnieje" >&2; exit 2; }
export GIT_AUTHOR_NAME="Ala Nowak" GIT_AUTHOR_EMAIL="ala@example.com"
export GIT_COMMITTER_NAME="Ala Nowak" GIT_COMMITTER_EMAIL="ala@example.com"

git init -q -b main "$cel"
cd "$cel"
git lfs install --local >/dev/null
git lfs track '*.psd' '*.mp4' >/dev/null
head -c 300000 /dev/urandom > okladka.psd
head -c 500000 /dev/urandom > film.mp4
echo "opis projektu" > opis.txt
git add -A
git commit -q -m "zasoby projektu"
echo "gotowe: $(git lfs ls-files | wc -l) pliki w LFS w $PWD"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `git-lfs` · danaco-id-0715 · plik `scripts/repo-lfs.sh`
