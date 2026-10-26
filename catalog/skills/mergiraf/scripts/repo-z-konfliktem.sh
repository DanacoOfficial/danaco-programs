#!/usr/bin/env bash
# skill: mergiraf
# danaco-id: danaco-id-0784
# program: mergiraf
# plik: scripts/repo-z-konfliktem.sh
#
# Tworzy repozytorium <katalog>, w którym gałęzie main i druga dopisały po jednym imporcie
# pod "import sys", po jednej nowej funkcji na końcu app.py i po jednym kluczu po "wersja" w conf.json.
# Git uzna wszystkie trzy miejsca za konflikt; mergiraf rozwiąże importy i JSON, funkcje zostawi.
# Użycie: repo-z-konfliktem.sh <katalog>   (katalog nie może istnieć)
set -euo pipefail

cel="${1:?podaj katalog repozytorium}"
[ ! -e "$cel" ] || { echo "katalog $cel już istnieje" >&2; exit 2; }
export GIT_AUTHOR_NAME="Ala Nowak" GIT_AUTHOR_EMAIL="ala@example.com"
export GIT_COMMITTER_NAME="Ala Nowak" GIT_COMMITTER_EMAIL="ala@example.com"
git init -q -b main "$cel"
cd "$cel"
printf 'import sys\n\n\ndef start():\n    return 1\n' > app.py
printf '{\n  "wersja": 1\n}\n' > conf.json
git add -A && git commit -q -m baza
git checkout -q -b druga
printf 'import sys\nimport re\n\n\ndef start():\n    return 1\n\n\ndef druga():\n    return 2\n' > app.py
printf '{\n  "wersja": 1,\n  "tryb": "test"\n}\n' > conf.json
git commit -q -am druga
git checkout -q main
printf 'import sys\nimport json\n\n\ndef start():\n    return 1\n\n\ndef glowna():\n    return 3\n' > app.py
printf '{\n  "wersja": 1,\n  "port": 80\n}\n' > conf.json
git commit -q -am glowna
echo "repozytorium z konfliktem: $PWD (main, druga)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mergiraf` · danaco-id-0784 · plik `scripts/repo-z-konfliktem.sh`
