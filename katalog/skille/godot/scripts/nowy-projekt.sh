#!/usr/bin/env bash
# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/nowy-projekt.sh
#
# Zakłada projekt gry z wzorca assets/gra-szablon: sceny, skrypty, motyw, mapa wejścia, testy i presety eksportu.
# Użycie: nowy-projekt.sh <katalog docelowy, pusty albo nieistniejący> "<nazwa gry>"
set -eu

if [ "$#" -ne 2 ]; then
    echo "użycie: nowy-projekt.sh <katalog> \"<nazwa gry>\"" >&2
    exit 2
fi

katalog_skilla=$(cd "$(dirname "$0")/.." && pwd)
cel=$1
nazwa=$2

if [ -d "$cel" ] && [ -n "$(ls -A "$cel")" ]; then
    echo "katalog $cel nie jest pusty" >&2
    exit 1
fi

mkdir -p "$cel"
cp -r "$katalog_skilla/assets/gra-szablon/." "$cel/"
sed -i "s|^config/name=.*|config/name=\"$nazwa\"|" "$cel/project.godot"
find "$cel" -type f ! -name '*.ttf' -exec sed -i '/danaco-id-0020/d;/Wszelkie prawa zastrzeżone/d' {} +
timeout -k 3 90 godot --headless --no-header --path "$cel" --import > /dev/null 2>&1
echo "projekt gotowy: $cel ($nazwa)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/nowy-projekt.sh`
