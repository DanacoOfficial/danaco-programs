#!/usr/bin/env bash
# skill: .
# danaco-id: danaco-id-0997
# program: vips
# plik: scripts/miniatury-wsad.sh
# Wsad miniatur: wszystkie JPEG, PNG, WebP, TIFF i HEIC z katalogu wejściowego (bez podkatalogów)
# do katalogu wyjściowego, równolegle po jednym wątku libvips na proces — przy wielu małych plikach
# to szybsze niż jeden proces wielowątkowy (100 zdjęć 1920 px: pętla 16,8 s, 8 procesów 2 s).
# Użycie: miniatury-wsad.sh KATALOG_WE KATALOG_WY [ROZMIAR='800x800>'] [WYJSCIE='%s.webp[Q=80]'] [PROCESY=8]
#   ROZMIAR jak -s w vipsthumbnail ('>' = tylko zmniejszaj), WYJSCIE jak --path (%s = nazwa bez rozszerzenia).
set -euo pipefail
WE=${1:?katalog wejściowy}; WY=${2:?katalog wyjściowy}
ROZMIAR=${3:-800x800>}; WZOR=${4:-%s.webp[Q=80]}; PROCESY=${5:-8}
mkdir -p "$WY"
WY=$(cd "$WY" && pwd)
find "$WE" -maxdepth 1 -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \
  -o -iname '*.tif' -o -iname '*.tiff' -o -iname '*.heic' \) -print0 |
  VIPS_CONCURRENCY=1 xargs -0 -r -P "$PROCESY" -I{} vipsthumbnail {} -s "$ROZMIAR" --path "$WY/$WZOR"
echo "miniatury: $(find "$WY" -maxdepth 1 -type f | wc -l) plików w $WY"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `.` · danaco-id-0997 · plik `scripts/miniatury-wsad.sh`
