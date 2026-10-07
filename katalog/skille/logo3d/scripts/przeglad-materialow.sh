#!/usr/bin/env bash
# Szybki przegląd materiałów (albo obrotów HDRI) jednego logo: seria małych renderów po kolei
# + plansza z podpisami. Służy do wyboru kierunku PRZED finałem (finał kosztuje 30–100× więcej).
# Użycie: przeglad-materialow.sh LOGO.svg KATALOG [MATERIAŁY="zloto chrom srebro miedz szczotkowany plastik mat szklo"] [-- dodatkowe argumenty logo3d]
#   Tryb HDRI: TRYB=hdri przeglad-materialow.sh LOGO.svg KAT "0 60 120 180 240 300" -- --material chrom --scena przezroczysta
set -uo pipefail
SVG=${1:?svg}; KAT=${2:?katalog}; LISTA=${3:-zloto chrom srebro miedz szczotkowany plastik mat szklo}
if [ $# -ge 3 ]; then shift 3; else shift $#; fi; [ "${1:-}" = "--" ] && shift
TU=$(dirname "$(readlink -f "$0")"); mkdir -p "$KAT"; t0=$(date +%s)
for x in $LISTA; do
  if [ "${TRYB:-material}" = hdri ]; then arg=(--hdri-obrot "$x"); else arg=(--material "$x"); fi
  s=$(date +%s.%N)
  bash "$TU/l3d.sh" --svg "$SVG" "${arg[@]}" --probki "${PROBKI:-16}" --rozdzielczosc "${ROZ:-480x270}" "$@" \
       -o "$KAT/$x.png" > "$KAT/$x.log" 2>&1 || { echo "BŁĄD $x (log: $KAT/$x.log)"; continue; }
  LC_ALL=C printf '%-14s %5.1f s\n' "$x" "$(echo "$(date +%s.%N) - $s" | bc)"
  magick "$KAT/$x.png" -background '#202020' -fill '#EEEEEE' -font DejaVu-Sans -pointsize 18 \
         -gravity south -splice 0x26 -annotate +0+3 "$x" "$KAT/$x-p.png"
done
magick montage "$KAT"/*-p.png -tile 4x -geometry +4+4 -background '#111111' "$KAT/plansza.png"
rm "$KAT"/*-p.png 2>/dev/null
echo "plansza: $KAT/plansza.png  (razem $(( $(date +%s) - t0 )) s)"
