#!/bin/bash
# skill: danaco-quality-check
# danaco-id: danaco-id-0643
# program: danaco-quality-check
# plik: scripts/module-audit.sh
# Ocena testów istniejącego, zatwierdzonego modułu: kontrola mierzy tylko zmienione linie, więc skrypt robi
# migawkę projektu, w której wskazane ścieżki są nowe dla gita, i uruchamia na niej kontrolę z pomiarem jakości.
# Oryginał nie jest zmieniany.
# Użycie: module-audit.sh KATALOG_PROJEKTU ŚCIEŻKA... (kod modułu i jego testy, względem katalogu projektu)
set -uo pipefail
projekt=${1:?podaj katalog projektu}
shift
[ $# -gt 0 ] || { echo "podaj ścieżki modułu i jego testów" >&2; exit 2; }
projekt=$(cd "$projekt" && pwd)
migawka=$(mktemp -d)
cleanup() {
  for plik in "${XDG_CACHE_HOME:-$HOME/.cache}"/quality-check/*/project.txt; do
    if [ -f "$plik" ] && grep -qF "$migawka" "$plik"; then rm -r -- "$(dirname "$plik")"; fi
  done
  rm -r -- "$migawka"
}
trap cleanup EXIT

(cd "$projekt" && git ls-files -co --exclude-standard -z | tar --null -T - -cf -) | tar -xf - -C "$migawka"
[ -d "$projekt/node_modules" ] && ln -s "$projekt/node_modules" "$migawka/node_modules"
cd "$migawka" || exit 2
git init -q
git config user.email audyt@przyklad.invalid
git config user.name audyt
git add -A
git rm -rq --cached -- "$@"
git commit -qm "baza bez modułu"
danaco-quality-check --quality
exit $?
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-quality-check` · danaco-id-0643 · plik `scripts/module-audit.sh`
