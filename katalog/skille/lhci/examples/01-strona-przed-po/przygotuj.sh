#!/usr/bin/env bash
# Generuje zasoby przykładu (duży obraz „hero” i jego wersje zoptymalizowane) do katalogów przed/ i po/.
set -euo pipefail
cd "$(dirname "$0")"
magick -size 2400x1600 plasma:fractal -blur 0x2 -quality 95 przed/hero.jpg            # ~1–2 MB, bez optymalizacji
magick przed/hero.jpg -resize 1200x800 -strip -quality 75 po/hero-1200.jpg
magick przed/hero.jpg -resize 600x400 -strip -quality 75 po/hero-600.jpg
cwebp -quiet -q 72 po/hero-1200.jpg -o po/hero-1200.webp
cwebp -quiet -q 72 po/hero-600.jpg -o po/hero-600.webp
ls -l przed/hero.jpg po/hero-*.{jpg,webp} | awk '{print $5, $9}'
