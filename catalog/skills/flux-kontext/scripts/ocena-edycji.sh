#!/usr/bin/env bash
# skill: flux-kontext
# danaco-id: danaco-id-0035
# program: flux-kontext
# plik: scripts/ocena-edycji.sh
# Ocena wariantów edycji: udział zmienionych pikseli, stałość obszaru, który miał zostać, zgodność z poleceniem (ImageReward, CLIP).
# Użycie: ocena-edycji.sh ORYGINAL.png "opis wyniku po angielsku" WARIANT.png... [--stale GEOMETRIA] [--bez-zgodnosci]
#   opis wyniku opisuje obraz po edycji, nie rozkaz ("a jar on a windowsill, blue evening outside"), do 35 tokenów.
#   --stale: prostokąt, który ma zostać nietknięty, w składni magick -crop, np. 40%x100%+0+0 (lewa część kadru).
# Kolumny: zmienione% (cały kadr, tolerancja 10%), stale_zmienione% (w obszarze --stale; powyżej 5% model ruszył to, co miało zostać), ir, clip.
# Zgodność: scripts/zgodnosc.py (uruchamiany poleceniem python-ocena) (ImageReward ≈ −3…+3, CLIP cosinus); porównuj warianty między sobą, różnica poniżej 0,15 ir nie rozstrzyga.
set -uo pipefail
ORYG=${1:?oryginal}; OPIS=${2:?opis}; shift 2
pliki=(); STALE=""; ZGODNOSC=1
while [ "$#" -gt 0 ]; do
  case "$1" in
    --stale) STALE=$2; shift 2 ;;
    --bez-zgodnosci) ZGODNOSC=0; shift ;;
    *) pliki+=("$1"); shift ;;
  esac
done
[ "${#pliki[@]}" -gt 0 ] || { echo "BŁĄD: podaj co najmniej jeden wariant" >&2; exit 2; }
SK=$(dirname "$(realpath "$0")")
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
declare -A ir clip
if [ "$ZGODNOSC" -eq 1 ]; then
  for p in "${pliki[@]}"; do printf '%s\t%s\n' "$(realpath "$p")" "$OPIS"; done > "$T/pary.tsv"
  while IFS=$'\t' read -r plik opis i h c; do ir[$plik]=$i; clip[$plik]=$c; done < <(
    OMP_NUM_THREADS=4 nice -n 10 python-ocena "$SK/zgodnosc.py" "$T/pary.tsv" --modele ir,hps,clip 2> /dev/null | tail -n +2)
fi
udzial() { # obraz1 obraz2 [crop]
  local a=$1 b=$2 k=${3:-} w h n
  if [ -n "$k" ]; then magick "$a" -crop "$k" +repage "$T/a.png"; magick "$b" -crop "$k" +repage "$T/b.png"; a=$T/a.png; b=$T/b.png; fi
  read -r w h < <(magick identify -format '%w %h\n' "$b" | head -n 1)
  n=$(magick compare -metric AE -fuzz 10% "$a" "$b" null: 2>&1 | cut -d' ' -f1)
  awk -v z="$n" -v w="$w" -v h="$h" 'BEGIN { printf "%.1f", 100 * z / (w * h) }'
}
printf 'plik\tzmienione%%\tstale_zmienione%%\tir\tclip\n'
for p in "${pliki[@]}"; do
  read -r W H < <(magick identify -format '%w %h\n' "$p" | head -n 1)
  magick "$ORYG" -resize "${W}x${H}!" "$T/o.png"
  z=$(udzial "$T/o.png" "$p")
  s=-; [ -n "$STALE" ] && s=$(udzial "$T/o.png" "$p" "$STALE")
  k=$(realpath "$p")
  printf '%s\t%s\t%s\t%s\t%s\n' "$p" "$z" "$s" "${ir[$k]:--}" "${clip[$k]:--}"
done | column -t -s $'\t'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flux-kontext` · danaco-id-0035 · plik `scripts/ocena-edycji.sh`
