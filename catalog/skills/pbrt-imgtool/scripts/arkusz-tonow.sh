#!/usr/bin/env bash
# skill: pbrt-imgtool
# danaco-id: danaco-id-0026
# program: pbrt-imgtool
# plik: scripts/arkusz-tonow.sh
# Składa arkusz wariantów obróbki jednego renderu EXR (bez mapowania, Reinhard, ACES, ACES z usunięciem świetlików),
# żeby wybrać mapowanie tonów po obejrzeniu obrazu, a nie z pamięci.
# Użycie: arkusz-tonow.sh RENDER.exr [ARKUSZ.png] [PROG_DESPIKE]   (domyślnie arkusz.png i próg 4)
set -euo pipefail
[ $# -ge 1 ] && [ -f "$1" ] || { echo "użycie: arkusz-tonow.sh RENDER.exr [ARKUSZ.png] [PROG_DESPIKE]" >&2; exit 2; }
wyjscie=${2:-arkusz.png}; prog=${3:-4}
roboczy=$(mktemp -d "${TMPDIR:-/tmp}/arkusz-tonow.XXXXXX")
trap 'rm -rf "$roboczy"' EXIT
pbrt-imgtool convert --outfile "$roboczy/a.png" "$1" > /dev/null 2>&1
pbrt-imgtool convert --tonemap --outfile "$roboczy/b.png" "$1" > /dev/null 2>&1
pbrt-imgtool convert --aces-filmic --outfile "$roboczy/c.png" "$1" > /dev/null 2>&1
pbrt-imgtool convert --aces-filmic --despike "$prog" --outfile "$roboczy/d.png" "$1" > /dev/null 2>&1
magick montage -label "bez mapowania" "$roboczy/a.png" -label "--tonemap" "$roboczy/b.png" \
  -label "--aces-filmic" "$roboczy/c.png" -label "aces + despike $prog" "$roboczy/d.png" \
  -tile 2x2 -geometry +6+6 -pointsize 14 "$wyjscie"
echo "zapisano $wyjscie ($(magick identify -format '%wx%h' "$wyjscie"))"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pbrt-imgtool` · danaco-id-0026 · plik `scripts/arkusz-tonow.sh`
