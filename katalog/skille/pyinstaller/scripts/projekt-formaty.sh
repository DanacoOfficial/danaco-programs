#!/usr/bin/env bash
# skill: pyinstaller
# danaco-id: danaco-id-0829
# program: pyinstaller
# plik: scripts/projekt-formaty.sh
# Użycie: projekt-formaty.sh [KATALOG]   (domyślnie bieżący)
# Tworzy mały program z importem dynamicznym (formaty.csv) i plikiem danych (szablony/stopka.txt),
# czyli dwoma rzeczami, których analiza importów PyInstallera nie widzi bez podpowiedzi.
set -euo pipefail
cel="${1:-.}"
mkdir -p "$cel/formaty" "$cel/szablony"
: > "$cel/formaty/__init__.py"
printf 'def fmt(kwota):\n    return f"netto={kwota}"\n' > "$cel/formaty/csv.py"
printf 'stopka Danaco\n' > "$cel/szablony/stopka.txt"
cat > "$cel/main.py" <<'EOF'
import importlib
import sys
from pathlib import Path


def zasob(wzgledna):
    baza = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return baza / wzgledna


modul = importlib.import_module(f"formaty.{sys.argv[1]}")
print(modul.fmt(100), "|", zasob("szablony/stopka.txt").read_text().strip())
EOF
echo "projekt gotowy: $cel/main.py"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pyinstaller` · danaco-id-0829 · plik `scripts/projekt-formaty.sh`
