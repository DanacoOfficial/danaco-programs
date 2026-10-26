#!/bin/sh
# skill: hugin-executor
# danaco-id: danaco-id-0970
# program: hugin_executor
# plik: scripts/kadry-testowe.sh
set -eu

if [ "$#" -gt 1 ]; then
    echo "użycie: kadry-testowe.sh [KATALOG]" >&2
    exit 2
fi
cd "${1:-.}"
magick -seed 7 -size 1600x600 plasma:fractal -blur 0x1 wzor.jpg
for i in 0 1 2; do
    magick wzor.jpg -crop "700x600+$((i * 450))+0" +repage "k$i.jpg"
done
echo "k0.jpg k1.jpg k2.jpg: 700x600, zakładka 250 px (36%), wzór 1600x600"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hugin-executor` · danaco-id-0970 · plik `scripts/kadry-testowe.sh`
