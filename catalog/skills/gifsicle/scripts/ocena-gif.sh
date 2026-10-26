#!/bin/bash
# skill: gifsicle · danaco-id: danaco-id-0966 · program: gifsicle · plik: scripts/ocena-gif.sh
# Średnie i najniższe ssimulacra2 klatek wariantów animacji GIF względem wzorca (klatki po -coalesce).
# Użycie: ocena-gif.sh WZORZEC.gif WARIANT.gif [WARIANT2.gif ...]
# Wzorzec i warianty muszą mieć te same wymiary i liczbę klatek (skalowanie porównuj osobno).
set -euo pipefail
wzorzec=$1; shift
tmp=$(mktemp -d "${TMPDIR:-/tmp}/ocena-gif.XXXXXX")
trap 'rm -r "$tmp"' EXIT
magick "$wzorzec" -coalesce "$tmp/w-%03d.png"
n=$(find "$tmp" -name 'w-*.png' | wc -l)
for wariant in "$@"; do
  rm -f "$tmp"/x-*.png
  magick "$wariant" -coalesce "$tmp/x-%03d.png"
  m=$(find "$tmp" -name 'x-*.png' | wc -l)
  if [ "$m" -ne "$n" ]; then
    echo "$wariant: inna liczba klatek ($m zamiast $n)"
    continue
  fi
  for i in $(seq 0 $((n - 1))); do
    k=$(printf %03d "$i")
    ssimulacra2 "$tmp/w-$k.png" "$tmp/x-$k.png"
  done | awk -v f="$wariant" -v b="$(stat -c%s "$wariant")" \
    '{s+=$1; if (NR==1 || $1<min) min=$1} END{printf "%s %d B klatek=%d ssimulacra2 srednio=%.1f min=%.1f\n", f, b, NR, s/NR, min}'
done
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gifsicle` · danaco-id-0966 · plik `scripts/ocena-gif.sh`
