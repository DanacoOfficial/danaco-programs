#!/usr/bin/env bash
# skill: magick · danaco-id: danaco-id-0976 · program: magick · plik: scripts/dobierz-jakosc.sh
# Dla jednego obrazu i każdego formatu (webp, avif, jxl, jpg) szuka NAJNIŻSZEJ jakości kodera, która
# jeszcze spełnia próg miary percepcyjnej, i wypisuje tabelę z rozmiarami; wygrywa najmniejszy plik.
# Użycie: dobierz-jakosc.sh WZOR KATALOG [PROG=80] [FORMATY="webp avif jxl jpg"]
#   MIARA=ssimulacra2 (domyślnie; próg ≥ PROG, 80 = wysoka jakość)  albo  MIARA=butteraugli (próg ≤ PROG,
#   domyślnie 1.0 gdy MIARA=butteraugli i PROG puste; < 1 niewidoczna różnica, > 2 widoczna).
#   WATKI=4 (koder). Wzorzec dostaje skalowanie/kadr wcześniej – ten skrypt niczego nie zmienia w pikselach.
set -uo pipefail; export LC_ALL=C
IN=${1:?wzorzec}; OUT=${2:?katalog}; MIARA=${MIARA:-ssimulacra2}
PROG=${3:-$([ "$MIARA" = butteraugli ] && echo 1.0 || echo 80)}; FORMATY=${4:-webp avif jxl jpg}; W=${WATKI:-4}
mkdir -p "$OUT"; b=$(basename "${IN%.*}")
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/jakosc.XXXX"); trap 'rm -r "$T"' EXIT
magick "$IN[0]" -auto-orient -alpha off -depth 8 "$T/wzor.png"      # miary porównują PNG bez alfy
koduj() { # format jakość wyjście
  case $1 in
    webp) cwebp -quiet -q "$2" -m 6 -mt -sharp_yuv "$T/wzor.png" -o "$3" ;;
    avif) avifenc -q "$2" -s 6 -j "$W" "$T/wzor.png" "$3" >/dev/null 2>&1 ;;
    jxl)  cjxl "$T/wzor.png" "$3" -q "$2" -e 7 --num_threads="$W" >/dev/null 2>&1 ;;
    jpg)  cjpegli "$T/wzor.png" "$3" -q "$2" >/dev/null 2>&1 ;;
  esac; }
dekoduj() { case $1 in jxl) djxl "$2" "$T/dek.png" --num_threads="$W" >/dev/null 2>&1 ;; *) magick "$2" -depth 8 "$T/dek.png" ;; esac; }
mierz() { # format plik -> liczba
  dekoduj "$1" "$2" || { echo -999; return; }
  if [ "$MIARA" = butteraugli ]; then butteraugli "$T/wzor.png" "$T/dek.png" 2>/dev/null | head -1 | awk '{print $1}'
  else ssimulacra2 "$T/wzor.png" "$T/dek.png" 2>/dev/null | tail -1; fi; }
spelnia() { awk -v s="$1" -v p="$PROG" -v m="$MIARA" 'BEGIN{ exit !((m=="butteraugli") ? (s<=p) : (s>=p)) }'; }
echo "wzorzec $(magick identify -format '%wx%h' "$T/wzor.png"), miara $MIARA, próg $PROG"
printf '%-6s %4s %8s %10s %8s\n' format q miara bajty czas_s
NAJ=""; NAJB=999999999999
for f in $FORMATY; do
  lo=10; hi=98; najq=""; t0=$(date +%s.%N)
  while [ $lo -le $hi ]; do
    q=$(( (lo+hi)/2 )); koduj "$f" "$q" "$T/x.$f"; s=$(mierz "$f" "$T/x.$f")
    if spelnia "$s"; then najq=$q; hi=$((q-1)); else lo=$((q+1)); fi
  done
  if [ -z "$najq" ]; then printf '%-6s %4s %8s %10s %8s\n' "$f" "-" "brak" "-" "-"; continue; fi
  koduj "$f" "$najq" "$OUT/$b.$f"; s=$(mierz "$f" "$OUT/$b.$f"); sz=$(stat -c %s "$OUT/$b.$f")
  printf '%-6s %4s %8.2f %10s %8.1f\n' "$f" "$najq" "$s" "$sz" "$(awk -v a="$t0" -v c="$(date +%s.%N)" 'BEGIN{print c-a}')"
  [ "$sz" -lt "$NAJB" ] && { NAJB=$sz; NAJ=$f; }
done
[ -n "$NAJ" ] && echo "najmniejszy: $NAJ ($NAJB B) w $OUT/$b.$NAJ" || { echo "żaden format nie spełnił progu"; exit 1; }
echo "uwaga: jxl nie wyświetla się w Chrome i Firefox bez flagi – na stronę publikuj avif/webp/jpg, jxl to archiwum"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `magick` · danaco-id-0976 · plik `scripts/dobierz-jakosc.sh`
