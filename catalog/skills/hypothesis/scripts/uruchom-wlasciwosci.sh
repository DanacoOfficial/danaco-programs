#!/usr/bin/env bash
# skill: hypothesis
# danaco-id: danaco-id-1026
# program: hypothesis
# plik: scripts/uruchom-wlasciwosci.sh
# Uruchamia testy właściwościowe Hypothesis z limitami serwera współdzielonego, pustym plikiem konfiguracji i statystykami.
# Użycie: uruchom-wlasciwosci.sh KATALOG_TESTOW [PROFIL=dev] [dodatkowe argumenty testów]
# Wymaga conftest.py z zarejestrowanymi profilami (assets/conftest.py). Kod wyjścia testów jest zachowany.
# Równoległość: dopisz `-n 2` do argumentów testów (pytest-xdist, najwyżej 4).
set -uo pipefail

if [ "$#" -lt 1 ]; then
  echo "użycie: $0 KATALOG_TESTOW [PROFIL] [argumenty testów]" >&2
  exit 64
fi
kat=$1; profil=${2:-dev}
if [ "$#" -gt 2 ]; then shift 2; else set --; fi
[ -d "$kat" ] || { echo "brak katalogu $kat" >&2; exit 64; }
python_testow=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python

cd "$kat" || exit 64
[ -f pytest.ini ] || [ -f pyproject.toml ] || [ -f tox.ini ] || printf '[pytest]\n' > pytest.ini
HYPOTHESIS_PROFILE="$profil" nice -n 10 timeout 1800 "$python_testow" -m pytest -q \
  --hypothesis-show-statistics "$@"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hypothesis` · danaco-id-1026 · plik `scripts/uruchom-wlasciwosci.sh`
