#!/usr/bin/env bash
# skill: freecadcmd
# danaco-id: danaco-id-0016
# program: freecadcmd
# plik: scripts/uruchom.sh
# Uruchamia skrypt Pythona w freecadcmd przez runpy, bez zapisu __pycache__ obok skryptu
# (freecadcmd plik.py importuje plik jak moduł i zostawia skompilowaną kopię w jego katalogu).
# Użycie: uruchom.sh skrypt.py   (dane dla skryptu przekazuj zmiennymi środowiska)
set -euo pipefail
[ $# -eq 1 ] || { echo "użycie: $0 skrypt.py" >&2; exit 2; }
skrypt=$(realpath "$1")
freecadcmd -c "import runpy, sys; sys.argv = ['$skrypt']; runpy.run_path('$skrypt', run_name='__main__')"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `freecadcmd` · danaco-id-0016 · plik `scripts/uruchom.sh`
