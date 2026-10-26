#!/bin/sh
# skill: python-notatniki
# danaco-id: danaco-id-0200
# program: python-notatniki
# plik: scripts/jadro-dane.sh
# Użycie: . jadro-dane.sh [KATALOG] — zakłada w KATALOG (domyślnie ./jupyter-jadra) jądro „dane”:
# Python środowiska notatników z bibliotekami środowiska python-dane (pandas, polars, duckdb)
# i eksportuje JUPYTER_PATH, żeby jupyter i papermill je widziały. Oba środowiska mają Python 3.13.
set -e
KATALOG="${1:-$PWD/jupyter-jadra}"
NB=/danaco-nexus/danaco-programs/code/python-notatniki/srodowisko/bin/python
DANE=/danaco-nexus/danaco-programs/code/python/srodowiska/dane/lib/python3.13/site-packages
[ -d "$DANE" ] || { echo "brak bibliotek python-dane: $DANE" >&2; return 1 2>/dev/null || exit 1; }
mkdir -p "$KATALOG/kernels/dane"
cat > "$KATALOG/kernels/dane/kernel.json" <<JSON
{"argv": ["$NB", "-m", "ipykernel_launcher", "-f", "{connection_file}"],
 "display_name": "Python 3 (dane: pandas, polars, duckdb)", "language": "python",
 "env": {"PYTHONPATH": "$DANE"}}
JSON
export JUPYTER_PATH="$KATALOG${JUPYTER_PATH:+:$JUPYTER_PATH}"
set +e

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-notatniki` · danaco-id-0200 · plik `scripts/jadro-dane.sh`
