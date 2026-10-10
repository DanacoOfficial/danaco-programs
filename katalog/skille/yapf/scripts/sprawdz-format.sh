#!/usr/bin/env bash
# skill: yapf
# danaco-id: danaco-id-0921
# program: yapf
# plik: scripts/sprawdz-format.sh
# Wypisuje pliki .py, które yapf przeformatowałby, bez zmieniania czegokolwiek, i podaje ich liczbę.
# Użycie: sprawdz-format.sh KATALOG [STYL]
# STYL: pep8, google, facebook, chromium albo plik ze stylem; bez argumentu yapf szuka .style.yapf,
# setup.cfg lub pyproject.toml w górę drzewa, a bez nich używa pep8.
# Kody wyjścia: 0 wszystkie pliki sformatowane, 1 są pliki do przeformatowania, 2 błąd użycia.
set -euo pipefail

katalog=${1:-}
styl=${2:-}
if [ ! -d "$katalog" ]; then
  echo "BŁĄD: użycie: sprawdz-format.sh KATALOG [STYL]" >&2
  exit 2
fi

opcje=()
[ -n "$styl" ] && opcje+=(--style "$styl")

razem=0
do_poprawy=0
while IFS= read -r -d '' plik; do
  razem=$((razem + 1))
  if ! yapf -q "${opcje[@]}" "$plik" > /dev/null 2>&1; then
    echo "do przeformatowania: $plik"
    do_poprawy=$((do_poprawy + 1))
  fi
done < <(find "$katalog" -name '*.py' -not -path '*/.*' -print0 | sort -z)

echo "plików: $razem, do przeformatowania: $do_poprawy"
[ "$do_poprawy" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `yapf` · danaco-id-0921 · plik `scripts/sprawdz-format.sh`
