#!/bin/bash
# skill: jpegoptim · danaco-id: danaco-id-0973 · program: jpegoptim · plik: scripts/dobierz-max.sh
# Najniższe jpegoptim -m (krok 5, od 95 w dół), przy którym ssimulacra2 względem oryginału osiąga próg.
# Użycie: dobierz-max.sh ZRODLO.jpg PROG KATALOG_WYNIKU
# Wynik: KATALOG_WYNIKU/<nazwa> i wiersz "plik: -mN rozmiar=B ssimulacra2=S"; kod 2, gdy żaden poziom nie spełnia progu.
set -euo pipefail
zrodlo=$1 prog=$2 wynik=$3
nazwa=$(basename "$zrodlo")
tmp=$(mktemp -d "${TMPDIR:-/tmp}/dobierz-max.XXXXXX")
trap 'rm -r "$tmp"' EXIT
magick "$zrodlo" "$tmp/wzorzec.png"
najlepsza="" opis=""
for q in 95 90 85 80 75 70 65 60 55 50; do
  jpegoptim -q -f -m"$q" --strip-all --keep-icc -o -d "$tmp" "$zrodlo"
  s=$(ssimulacra2 "$tmp/wzorzec.png" "$tmp/$nazwa")
  awk -v s="$s" -v p="$prog" 'BEGIN{exit !(s+0 >= p+0)}' || break
  najlepsza=$q
  opis="rozmiar=$(stat -c%s "$tmp/$nazwa") ssimulacra2=$s"
  cp "$tmp/$nazwa" "$tmp/wybrany.jpg"
done
if [ -z "$najlepsza" ]; then
  echo "$nazwa: prog $prog nieosiagalny nawet przy -m95" >&2
  exit 2
fi
mkdir -p "$wynik"
cp "$tmp/wybrany.jpg" "$wynik/$nazwa"
echo "$nazwa: -m$najlepsza $opis"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jpegoptim` · danaco-id-0973 · plik `scripts/dobierz-max.sh`
