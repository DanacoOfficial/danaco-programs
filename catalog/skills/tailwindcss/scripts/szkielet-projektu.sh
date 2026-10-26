#!/usr/bin/env bash
# skill: tailwindcss
# danaco-id: danaco-id-1246
# program: tailwindcss
# plik: scripts/szkielet-projektu.sh
# Zakłada katalog projektu ze stylami: wejscie.css z tokenami startowymi, podstawy.css
# i stronę kontrolną index.html (karta stylów), a następnie buduje CSS.
# Użycie: szkielet-projektu.sh KATALOG
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Użycie: $0 KATALOG" >&2
  exit 2
fi
katalog=$1
skill=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)

if [ -e "$katalog/wejscie.css" ]; then
  echo "Katalog $katalog ma już wejscie.css; szkielet nie nadpisuje projektu." >&2
  exit 1
fi
mkdir -p "$katalog"
cp "$skill/assets/tokeny-startowe.css" "$katalog/wejscie.css"
cp "$skill/assets/podstawy.css" "$katalog/podstawy.css"
cp "$skill/assets/karta-stylow.html" "$katalog/index.html"
(cd "$katalog" && timeout 60 tailwindcss -i wejscie.css -o style.css --minify 2>&1 | tail -n 1)
echo "Szkielet gotowy: $katalog (wejscie.css, podstawy.css, index.html, style.css)"

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tailwindcss` · danaco-id-1246 · plik `scripts/szkielet-projektu.sh`
