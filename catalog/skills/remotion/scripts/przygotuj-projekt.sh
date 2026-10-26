#!/bin/bash
# skill: remotion
# danaco-id: danaco-id-1166
# program: remotion
# plik: scripts/przygotuj-projekt.sh
# Zakłada projekt Remotion w katalogu KATALOG: kod z assets/projekt, public/ (zdjęcie testowe, krój z polskimi znakami)
# i node_modules. node_modules to dowiązanie do jednej kopii szablonu na koncie (REMOTION_KOPIA), bo Remotion zapisuje
# w node_modules przeglądarkę (ok. 220 MB) i pamięć webpacka; dowiązanie wprost do szablonu w katalogu programów
# zapisywałoby tam. Pierwsze wywołanie kopiuje szablon (ok. 750 MB z przeglądarką), kolejne używają kopii.
# Użycie: przygotuj-projekt.sh KATALOG [--pelna-kopia]   (--pelna-kopia: własne node_modules zamiast dowiązania)
set -euo pipefail
cel=$1
tryb=${2:-}
skill_dir=$(cd "$(dirname "$0")/.." && pwd)
szablon=/danaco-nexus/danaco-programs/video/remotion/szablon
kopia=${REMOTION_KOPIA:-${TMPDIR:-/tmp}/remotion-node-modules}
mkdir -p "$cel/public"
cp -r "$skill_dir/assets/projekt/src" "$cel/"
cat > "$cel/warianty.json" <<'JSON'
[{"nazwa":"Fotel Wenecja","cena":"1 299 zł","akcent":"#c2410c"},{"nazwa":"Sofa Łódź","cena":"3 450 zł","akcent":"#0e7490"}]
JSON
cp "$szablon/package.json" "$cel/"
cp /danaco-nexus/danaco-programs/assets/kroje/IBMPlexSerif-Bold.ttf "$cel/public/marka.ttf"
ffmpeg -nostdin -v error -y -f lavfi -i "testsrc2=s=960x1080" -frames:v 1 "$cel/public/foto.jpg"
if [ "$tryb" = "--pelna-kopia" ]; then
  cp -r "$szablon/node_modules" "$cel/"
else
  if [ ! -d "$kopia/node_modules" ]; then
    mkdir -p "$kopia"
    cp -r "$szablon/node_modules" "$kopia/node_modules.tmp"
    mv "$kopia/node_modules.tmp" "$kopia/node_modules"
  fi
  ln -sfn "$kopia/node_modules" "$cel/node_modules"
fi
echo "projekt: $cel"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `remotion` · danaco-id-1166 · plik `scripts/przygotuj-projekt.sh`
