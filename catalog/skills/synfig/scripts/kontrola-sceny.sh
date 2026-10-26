#!/usr/bin/env bash
# skill: synfig
# danaco-id: danaco-id-1173
# program: synfig
# plik: scripts/kontrola-sceny.sh
# Sprawdza scenę Synfig bez pełnego renderu: parametry płótna, klatka kontrolna i siatka klatek z całej animacji.
# Użycie: kontrola-sceny.sh SCENA.sif [KATALOG_WYNIKU=.] [LICZBA_KLATEK_W_SIATCE=6]
set -euo pipefail
[ $# -ge 1 ] && [ -f "$1" ] || { echo "użycie: kontrola-sceny.sh SCENA.sif [KATALOG] [LICZBA]" >&2; exit 2; }
scena=$1; katalog=${2:-.}; n=${3:-6}
mkdir -p "$katalog"
informacje=$(synfig "$scena" --canvas-info=w,h,frame_rate,time_start,time_end,frame_end 2>/dev/null | grep -E '^[a-z_]+=' || true)
[ -n "$informacje" ] || { echo "synfig nie wczytał sceny $scena" >&2; exit 1; }
echo "$informacje" | tr '\n' ' '; echo
koniec=$(sed -n 's/^frame_end=//p' <<<"$informacje")
praca=$(mktemp -d); trap 'rm -rf "$praca"' EXIT
nice -n 10 synfig -q -T "${WATKI:-4}" -w 320 -h 180 "$scena" -t png --sequence-separator=_ -o "$praca/k.png" >/dev/null 2>&1 \
  || { echo "render podglądu nie powiódł się" >&2; exit 1; }
ls "$praca"/k_*.png >/dev/null 2>&1 || { echo "brak klatek podglądu" >&2; exit 1; }
total=$(ls "$praca"/k_*.png | wc -l)
krok=$(( total / n )); (( krok >= 1 )) || krok=1
ffmpeg -nostdin -v error -y -framerate 1 -i "$praca/k_%04d.png" -vf "select='not(mod(n,$krok))',tile=${n}x1" -frames:v 1 -update 1 "$katalog/siatka.png"
[ -s "$katalog/siatka.png" ] || { echo "nie powstała siatka klatek" >&2; exit 1; }
echo "klatek $total (ostatnia ${koniec}), siatka $katalog/siatka.png co $krok klatek"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `synfig` · danaco-id-1173 · plik `scripts/kontrola-sceny.sh`
