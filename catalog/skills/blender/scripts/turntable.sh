#!/usr/bin/env bash
# skill: blender
# danaco-id: danaco-id-0006
# program: blender
# plik: scripts/turntable.sh
#
# Obrót produktu 360° (turntable) do MP4/WebM: studio-produkt.py --obrot N → klatki → ffmpeg,
# kontrola pętli (ostatnia klatka → pierwsza ma różnić się jak sąsiednie, nie więcej).
# Użycie: turntable.sh MODEL KATALOG [KLATKI=72] [-- argumenty studio-produkt.py, np. --wysokosc 0.26]
#   zmienne: ROZ=960x960 PROBKI=24 FPS=24
set -uo pipefail
M=${1:?model}; K=${2:?katalog}; N=${3:-72}
if [ $# -ge 3 ]; then shift 3; else shift $#; fi; [ "${1:-}" = "--" ] && shift
TU=$(dirname "$(readlink -f "$0")"); mkdir -p "$K/klatki"; t0=$(date +%s)
bash "$TU/b8.sh" -P "$TU/studio-produkt.py" -- --model "$M" --obrot "$N" --rozdzielczosc "${ROZ:-960x960}" \
     --probki "${PROBKI:-24}" "$@" -o "$K/klatki/k_" > "$K/log.txt" 2>&1 || { echo "BŁĄD – $K/log.txt"; exit 1; }
t1=$(date +%s)
ffmpeg -v error -y -framerate "${FPS:-24}" -i "$K/klatki/k_%04d.png" -c:v libx264 -crf 20 -preset slow \
       -pix_fmt yuv420p -movflags +faststart "$K/turntable.mp4"
ffmpeg -v error -y -framerate "${FPS:-24}" -i "$K/klatki/k_%04d.png" -c:v libvpx-vp9 -crf 34 -b:v 0 \
       -row-mt 1 -threads 8 "$K/turntable.webm"
r() { magick compare -metric RMSE "$1" "$2" null: 2>&1 | sed -E 's/.*\(([0-9.e-]+)\).*/\1/'; }
L=$(printf '%04d' "$N"); sas=$(r "$K/klatki/k_0001.png" "$K/klatki/k_0002.png"); szew=$(r "$K/klatki/k_$L.png" "$K/klatki/k_0001.png")
echo "klatki: $N w $((t1-t0)) s ($(echo "scale=2; ($t1-$t0)/$N" | bc) s/kl.) | mp4 $(stat -c %s "$K/turntable.mp4") B | webm $(stat -c %s "$K/turntable.webm") B"
LC_ALL=C awk -v a="$sas" -v b="$szew" 'BEGIN{printf "sąsiednie klatki RMSE %.2f%%, szew pętli (ostatnia→pierwsza) %.2f%% %s\n", a*100, b*100, (b<a*1.5?"OK – pętla bez skoku":"SKOK – sprawdź klucze obrotu")}'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender` · danaco-id-0006 · plik `scripts/turntable.sh`
