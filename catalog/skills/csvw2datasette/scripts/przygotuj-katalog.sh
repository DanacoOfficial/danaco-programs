#!/bin/bash
# skill: csvw2datasette · danaco-id: danaco-id-0119 · program: csvw2datasette · plik: scripts/przygotuj-katalog.sh
# Tworzy katalog wyjściowy, odmawia nadpisania istniejącej bazy i po konwersji wypisuje tabele z liczbami wierszy.
set -euo pipefail
if [ "$#" -ne 2 ]; then
  echo "użycie: przygotuj-katalog.sh METADANE.json KATALOG" >&2
  exit 64
fi
if [ -e "$2/datasette.db" ]; then
  echo "BŁĄD: $2/datasette.db już istnieje; csvw2datasette go nie nadpisze — wskaż nowy katalog" >&2
  exit 1
fi
mkdir -p "$2"
csvw2datasette -o "$2" "$1" > /dev/null
python3 -I - "$2/datasette.db" <<'PY'
import sqlite3
import sys

polaczenie = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
for (nazwa,) in polaczenie.execute("select name from sqlite_master where type='table' order by name").fetchall():
    liczba = polaczenie.execute(f'select count(*) from "{nazwa}"').fetchone()[0]
    print(f'tabela "{nazwa}": liczba wierszy {liczba}')
PY
echo "metadane zbioru: $2/datasette-metadata.json"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csvw2datasette` · danaco-id-0119 · plik `scripts/przygotuj-katalog.sh`
