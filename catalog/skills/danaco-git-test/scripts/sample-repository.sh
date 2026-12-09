#!/usr/bin/env bash
# skill: danaco-git-test
# danaco-id: danaco-id-1313
# program: danaco-git-test
# plik: scripts/sample-repository.sh
# Tworzy próbne repozytorium git w katalogu podanym pierwszym argumentem; drugi argument wybiera błąd.
# Rodzaje: konflikt (znaczniki scalania w src/app.py), wersja (wersja nagłówka różna od pliku VERSION), czyste (bez błędu).
set -euo pipefail
katalog="${1:?podaj katalog repozytorium}"
rodzaj="${2:-czyste}"
mkdir -p "$katalog/src"
cd "$katalog"
git init -q
printf '1.2.0\n' > VERSION
case "$rodzaj" in
  konflikt)
    printf 'VALUE = 1\n<<<<<<< HEAD\nLIMIT = 2\n=======\nLIMIT = 3\n>>>>>>> feature\n' > src/app.py ;;
  wersja)
    printf '# Copyright (c) 2026 Danaco Official\n# Version:          1.0.0\nVALUE = 1\n' > src/app.py ;;
  czyste)
    printf '# Copyright (c) 2026 Danaco Official\n# Version:          1.2.0\nVALUE = 1\n' > src/app.py ;;
  *)
    echo "nieznany rodzaj: $rodzaj (konflikt, wersja, czyste)" >&2; exit 2 ;;
esac
git add -A
echo "$PWD"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
