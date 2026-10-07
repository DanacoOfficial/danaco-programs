#!/usr/bin/env bash
# Generuje obrazy strony (600/800/1200 px, JPEG + WebP) do strona/ – pliki binarne nie są trzymane w pakiecie.
set -euo pipefail
cd "$(dirname "$0")/strona"
magick -size 2400x1600 plasma:fractal -blur 0x2 -resize 1200x800 -strip -quality 75 hero-1200.jpg
for w in 600 800; do magick hero-1200.jpg -resize ${w}x -strip -quality 75 hero-$w.jpg; done
for w in 600 800 1200; do cwebp -quiet -q 72 hero-$w.jpg -o hero-$w.webp; done
ls -l hero-* | awk '{print $5, $9}'
