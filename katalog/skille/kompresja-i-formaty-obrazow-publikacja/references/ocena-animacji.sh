#!/bin/bash
# Średnie ssimulacra2 trzech klatek (5, 22, 40) wariantów animacji względem źródła.
# Uzycie: ocena-animacji.sh zrodlo.mp4 wariant1.gif wariant2.webp wynik.mp4 ...
# Sprawdzone 02.10.2026 (ffmpeg9; -vsync nie istnieje w ffmpeg 9 -> -fps_mode passthrough).
# Animowanego WebP ffmpeg9 nie dekoduje klatkami w kazdej wersji - wtedy "brak klatek".
set -u
Z="$1"; shift
K=$(mktemp -d "${TMPDIR:-/tmp}/anim.XXXXXX")
kl(){ ffmpeg9 -v error -i "$1" -vf "select='eq(n\,5)+eq(n\,22)+eq(n\,40)'" -fps_mode passthrough -y "$2_%d.png"; }
kl "$Z" "$K/src"
for f in "$@"; do
  rm -f "$K"/x_*.png; kl "$f" "$K/x" 2>/dev/null
  if [ "$(ls "$K"/x_*.png 2>/dev/null | wc -l)" -lt 3 ]; then echo "$f: brak klatek (dekoder)"; continue; fi
  s=$(for i in 1 2 3; do ssimulacra2 "$K/src_$i.png" "$K/x_$i.png" 2>/dev/null; done | tr ',' '.' | awk '{s+=$1} END{printf "%.1f", s/NR}')
  printf "%-16s %10s B  ssimulacra2=%s\n" "$f" "$(stat -c%s "$f")" "$s"
done
rm -r "$K"
