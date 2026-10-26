#!/usr/bin/env bash
# skill: code-maat
# danaco-id: danaco-id-0671
# program: code-maat
# plik: scripts/log-probny.sh
#
# Tworzy repozytorium <katalog> z sześcioma commitami dwóch autorów: a.py i b.py zmieniane razem
# w trzech commitach (ukryte sprzężenie), b.py raz osobno, c.md dwa razy osobno; potem zapisuje
# log.txt w formacie wymaganym przez code-maat -c git2.
# Użycie: log-probny.sh <katalog>   (katalog nie może istnieć)
set -euo pipefail

cel="${1:?podaj katalog repozytorium}"
[ ! -e "$cel" ] || { echo "katalog $cel już istnieje" >&2; exit 2; }
git init -q -b main "$cel"
cd "$cel"
n=0
zatwierdz() {
  local autor="$1"; shift
  n=$((n + 1))
  for plik in "$@"; do echo "zmiana $n" >> "$plik"; done
  git add -A
  git -c user.name="$autor" -c user.email=dev@example.com commit -q -m "zmiana $n"
}
zatwierdz "Ala Nowak" a.py b.py
zatwierdz "Bartek Kowal" c.md
zatwierdz "Ala Nowak" a.py b.py
zatwierdz "Bartek Kowal" b.py
zatwierdz "Ala Nowak" a.py b.py
zatwierdz "Bartek Kowal" c.md
git log --all --numstat --date=short --pretty=format:'--%h--%ad--%aN' --no-renames > log.txt
echo "log: $PWD/log.txt ($(grep -c '^--' log.txt) commitów)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `code-maat` · danaco-id-0671 · plik `scripts/log-probny.sh`
