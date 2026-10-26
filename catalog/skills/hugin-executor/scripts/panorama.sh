#!/bin/sh
# skill: hugin-executor
# danaco-id: danaco-id-0970
# program: hugin_executor
# plik: scripts/panorama.sh
set -eu

if [ "$#" -lt 4 ]; then
    echo "użycie: panorama.sh PREFIKS KĄT_POZIOMY PROJEKCJA KADR… (np. wynik 40 1 k*.jpg)" >&2
    exit 2
fi
prefiks=$1
fov=$2
projekcja=$3
shift 3
watki=${WATKI:-4}
export OMP_NUM_THREADS="$watki"

pto_gen -f "$fov" -o "$prefiks.pto" "$@" > "$prefiks.log" 2>&1
cpfind --ncores="$watki" --linearmatch -o "$prefiks.pto" "$prefiks.pto" >> "$prefiks.log" 2>&1
cpclean -o "$prefiks.pto" "$prefiks.pto" >> "$prefiks.log" 2>&1
if ! checkpto "$prefiks.pto" 2>&1 | tee -a "$prefiks.log" | grep -q 'All images are connected'; then
    echo "panorama.sh: kadry niepołączone — za mała zakładka albo jednolita powierzchnia (dziennik $prefiks.log)" >&2
    exit 1
fi
autooptimiser -a -m -l -s -o "$prefiks.pto" "$prefiks.pto" >> "$prefiks.log" 2>&1
pano_modify --projection="$projekcja" --canvas=AUTO --crop=AUTO -o "$prefiks.pto" "$prefiks.pto" >> "$prefiks.log" 2>&1
checkpto "$prefiks.pto" 2>&1 | grep -E 'control points|Mean error'
hugin_executor -t "$watki" --stitching --prefix="$prefiks" "$prefiks.pto" >> "$prefiks.log" 2>&1
echo "zapisano $prefiks.tif"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hugin-executor` · danaco-id-0970 · plik `scripts/panorama.sh`
