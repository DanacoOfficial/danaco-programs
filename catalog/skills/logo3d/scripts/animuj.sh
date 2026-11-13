#!/usr/bin/env bash
# skill: logo3d
# danaco-id: danaco-id-0021
# program: logo3d
# plik: scripts/animuj.sh
#
# Użycie: animuj.sh LOGO.svg KATALOG TYP [KLATKI=72] [-- argumenty logo3d, np. --material chrom]
# TYP: blysk, kolysanie, wjazd albo obrot. Zmienne: FPS=24 PROBKI=24 ROZ=960x540 WATKI=8 GIF=1.
# Zapisuje scenę logo3d do .blend, renderuje klatki Cycles skryptem animacja-logo.py i koduje
# MP4 H.264 oraz WebM VP9 (opcjonalnie GIF), z limitem wątków i czasu.
set -uo pipefail
SVG=${1:?svg}; KAT=${2:?katalog}; TYP=${3:?typ}; N=${4:-72}
if [ $# -ge 4 ]; then shift 4; else shift $#; fi; [ "${1:-}" = "--" ] && shift
TU=$(dirname "$(readlink -f "$0")"); mkdir -p "$KAT/klatki"
FPS=${FPS:-24}; PROBKI=${PROBKI:-24}; ROZ=${ROZ:-960x540}
K=/danaco-nexus/danaco-cache/accounts/$(id -un)
export XDG_CACHE_HOME="$K/.cache" BLENDER_USER_RESOURCES="$K/blender-logo3d"
t0=$(date +%s)
# 1) scena: render 1 próbki w małej rozdzielczości o tych samych proporcjach (kadr liczony z proporcji)
W=${ROZ%x*}; H=${ROZ#*x}
bash "$TU/l3d.sh" --svg "$SVG" --probki 1 --rozdzielczosc "$((W/8))x$((H/8))" "$@" \
     --blend "$KAT/scena.blend" -o "$KAT/klatki/_szkic.png" > "$KAT/log.txt" 2>&1 || { echo "BŁĄD logo3d – $KAT/log.txt"; exit 1; }
rm "$KAT/klatki/_szkic.png"
# 2) klatki
nice -n 19 ionice -c3 timeout "${LIMIT:-3600}" /danaco-nexus/danaco-programs/3d/blender/program/blender -b "$KAT/scena.blend" \
  -t "${WATKI:-8}" --python-exit-code 1 -P "$TU/animacja-logo.py" -- --typ "$TYP" --klatki "$N" --fps "$FPS" \
  --probki "$PROBKI" --rozdzielczosc "$ROZ" --wyjscie "$KAT/klatki/k_" >> "$KAT/log.txt" 2>&1 \
  || { echo "BŁĄD renderu klatek – $KAT/log.txt"; exit 1; }
t1=$(date +%s)
# 3) wideo: H.264 yuv420p (wszędzie odtwarzalne), faststart (start przed pobraniem całości), WebM VP9
ffmpeg -v error -y -framerate "$FPS" -i "$KAT/klatki/k_%04d.png" -c:v libx264 -crf 18 -preset slow \
  -pix_fmt yuv420p -movflags +faststart "$KAT/logo-$TYP.mp4"
ffmpeg -v error -y -framerate "$FPS" -i "$KAT/klatki/k_%04d.png" -c:v libvpx-vp9 -crf 32 -b:v 0 \
  -row-mt 1 -threads 8 "$KAT/logo-$TYP.webm"
if [ "${GIF:-0}" = 1 ]; then
  ffmpeg -v error -y -framerate "$FPS" -i "$KAT/klatki/k_%04d.png" -vf "fps=15,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" "$KAT/logo-$TYP.gif"
fi
echo "klatki: $N × $ROZ, $PROBKI próbek: $((t1-t0)) s ($(echo "scale=2; ($t1-$t0)/$N" | bc) s/klatkę)"
for f in "$KAT"/logo-"$TYP".*; do echo "$(basename "$f"): $(stat -c %s "$f") B"; done
# miarą płynności jest różnica między klatkami: skoki > 3× mediany = szarpnięcie/migotanie
python3 - "$KAT/klatki" <<'PY'
import subprocess, sys, glob, statistics
k = sorted(glob.glob(sys.argv[1] + "/k_*.png"))
r = []
for x, y in zip(k, k[1:]):
    o = subprocess.run(["magick", "compare", "-metric", "RMSE", x, y, "null:"], capture_output=True, text=True).stderr
    r.append(float(o.split("(")[1].split(")")[0]))
med = statistics.median(r)
skoki = [i + 1 for i, v in enumerate(r) if v > 3 * med and v > 0.01]
print(f"różnica między klatkami: mediana {med*100:.2f}%, max {max(r)*100:.2f}%, skoki (>3× mediany): {skoki or 'brak'}")
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `logo3d` · danaco-id-0021 · plik `scripts/animuj.sh`
