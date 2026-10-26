#!/usr/bin/env bash
# skill: magick · danaco-id: danaco-id-0976 · program: magick · plik: scripts/wsad-z-pomiarem.sh
# Wsad setek plików: skalowanie do szerokości i formatu, równolegle, z pomiarem czasu całości i na plik,
# liczbą wyników i sumą rozmiarów. Porównuje silniki, żeby wybór był liczbą, nie przekonaniem.
# Użycie: wsad-z-pomiarem.sh KATALOG_WEJ KATALOG_WY SZEROKOSC FORMAT [SILNIK=magick|vips] [PROCESY=4] [JAKOSC=82]
# Wynik: pliki w KATALOG_WY/SILNIK/, jedna linia podsumowania na stdout. Oryginały nie są zmieniane.
set -uo pipefail; export LC_ALL=C
WEJ=${1:?katalog wejściowy}; WY=${2:?katalog wyjściowy}; SZ=${3:?szerokość}; FMT=${4:?format}
SIL=${5:-magick}; P=${6:-4}; Q=${7:-82}
D=$(realpath -m "$WY/$SIL"); mkdir -p "$D"   # bezwzględna: vipsthumbnail liczy -o od katalogu pliku wejściowego
mapfile -t PLIKI < <(find "$WEJ" -maxdepth 1 -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' -o -iname '*.tif' \) | sort)
N=${#PLIKI[@]}; [ "$N" -gt 0 ] || { echo "brak plików w $WEJ"; exit 1; }
export SZ FMT Q D SIL
jeden() { f=$1; o="$D/$(basename "${f%.*}").$FMT"
  case $SIL in
    # OMP_NUM_THREADS=1: P procesów po 1 wątku daje więcej niż jeden proces po wielu wątkach
    magick) OMP_NUM_THREADS=1 magick "$f" -auto-orient -resize "${SZ}x>" -strip -quality "$Q" "$o" ;;
    vips)   vipsthumbnail "$f" --size "${SZ}x100000" -o "$D/%s.$FMT[Q=$Q,strip]" ;;
  esac; }
export -f jeden
t0=$(date +%s.%N)
printf '%s\0' "${PLIKI[@]}" | nice -n 10 xargs -0 -P "$P" -I{} bash -c 'jeden "$1"' _ {} 2>"$D/.bledy"
t1=$(date +%s.%N)
OK=$(find "$D" -maxdepth 1 -type f -name "*.$FMT" | wc -l); B=$(find "$D" -maxdepth 1 -type f -name "*.$FMT" -printf '%s\n' | awk '{s+=$1} END{print s+0}')
awk -v s="$SIL" -v n="$N" -v ok="$OK" -v a="$t0" -v b="$t1" -v p="$P" -v by="$B" 'BEGIN{ t=b-a;
  printf "%s: %d z %d plików, %.1f s łącznie, %.3f s/plik, %d procesów, %.1f MB\n", s, ok, n, t, t/n, p, by/1e6 }'
if [ -s "$D/.bledy" ]; then echo "błędy (pierwsze 3):"; head -3 "$D/.bledy"; exit 1; fi
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `magick` · danaco-id-0976 · plik `scripts/wsad-z-pomiarem.sh`
