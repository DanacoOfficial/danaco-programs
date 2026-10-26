#!/bin/bash
# skill: vsk · danaco-id: danaco-id-0624 · program: vsk · plik: scripts/nowy-szkic.sh
# Tworzy projekt szkicu vsketch bez sieci (vsk init pobiera szablon z GitHuba): nowy-szkic.sh NAZWA [KATALOG_NADRZĘDNY].
# Powstają trzy pliki szablonu: sketch_NAZWA.py (klasa NazwaSketch), config/.gitignore, output/.gitignore. Nazwa: małe litery, cyfry, podkreślenia.
set -euo pipefail
nazwa=${1:?użycie: nowy-szkic.sh NAZWA [KATALOG_NADRZĘDNY]}
katalog=${2:-.}
[[ $nazwa =~ ^[a-z][a-z0-9_]*$ ]] || { echo "BŁĄD: nazwa tylko z małych liter, cyfr i podkreśleń, od litery" >&2; exit 2; }
projekt="$katalog/$nazwa"
[ ! -e "$projekt" ] || { echo "BŁĄD: $projekt już istnieje" >&2; exit 2; }
klasa=$(echo "$nazwa" | sed -E 's/(^|_)([a-z0-9])/\U\2/g')Sketch
mkdir -p "$projekt/config" "$projekt/output"
printf '/*.json\n' > "$projekt/config/.gitignore"
: > "$projekt/output/.gitignore"
sed "s/KlasaSketch/$klasa/g" "$(dirname "$(readlink -f "$0")")/../assets/sketch_szablon.py" > "$projekt/sketch_$nazwa.py"
echo "OK $projekt/sketch_$nazwa.py (klasa $klasa)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
