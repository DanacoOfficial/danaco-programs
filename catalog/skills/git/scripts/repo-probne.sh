#!/usr/bin/env bash
# skill: git
# danaco-id: danaco-id-0712
# program: git
# plik: scripts/repo-probne.sh
#
# Tworzy <katalog>/repo — repozytorium próbne do ćwiczeń: 20 commitów, regresja w commicie 13 (plik stan.txt
# zmienia blad=0 na blad=1), plik przeniesiony git mv, tag v0.1 na pierwszym commicie,
# gałąź funkcja oraz gołe repozytorium <katalog>/zdalne.git z uploadpack.allowFilter do klonów częściowych.
# Użycie: repo-probne.sh <katalog>   (katalog nie może istnieć)
set -euo pipefail

cel="${1:?podaj katalog docelowy}"
[ ! -e "$cel" ] || { echo "katalog $cel już istnieje" >&2; exit 2; }
export GIT_AUTHOR_NAME="Ala Nowak" GIT_AUTHOR_EMAIL="ala@example.com"
export GIT_COMMITTER_NAME="Ala Nowak" GIT_COMMITTER_EMAIL="ala@example.com"

git init -q -b main "$cel/repo"
cd "$cel/repo"
mkdir -p modul-a modul-b
echo "pierwsza wersja" > modul-a/opis.txt
echo "blad=0" > stan.txt
git add -A
git commit -q -m "start projektu"
git tag v0.1

for n in $(seq 2 20); do
  echo "zmiana $n" >> modul-b/dziennik.txt
  if [ "$n" -eq 13 ]; then
    echo "blad=1" > stan.txt
  fi
  if [ "$n" -eq 16 ]; then
    git mv -k modul-a/opis.txt modul-b/opis.txt
  fi
  git add -A
  git commit -q -m "modul-b: zmiana $n"
done

git branch funkcja HEAD~3
git config uploadpack.allowFilter true
git clone -q --bare . ../zdalne.git
git -C ../zdalne.git config uploadpack.allowFilter true
echo "gotowe: $(git rev-list --count HEAD) commitów w $PWD"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `git` · danaco-id-0712 · plik `scripts/repo-probne.sh`
