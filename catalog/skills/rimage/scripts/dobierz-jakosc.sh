#!/usr/bin/env bash
# skill: rimage
# danaco-id: danaco-id-0992
# program: rimage
# plik: scripts/dobierz-jakosc.sh
# Szuka najniższego parametru jakości rimage, przy którym różnica dssim względem oryginału mieści się w progu.
# Użycie: dobierz-jakosc.sh ORYGINAL.png jpg|webp|avif PROG_DSSIM
#   Przykład progu: 0.0025 dla zdjęć w treści strony (0 = identyczne; mniej = lepiej).
# Kod wyjścia: 0 znaleziono jakość, 1 nawet najwyższa jakość przekracza próg, 2 błąd użycia.
set -uo pipefail

if [ "$#" -ne 3 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: użycie: dobierz-jakosc.sh ORYGINAL.png jpg|webp|avif PROG_DSSIM" >&2
  exit 2
fi

oryginal=$1
format=$2
prog=$3
case "$format" in
  jpg) koder=mozjpeg; rozszerzenie=jpg ;;
  webp) koder=webp; rozszerzenie=webp ;;
  avif) koder=avif; rozszerzenie=avif ;;
  *) echo "BŁĄD: format to jpg, webp albo avif" >&2; exit 2 ;;
esac

katalog=$(mktemp -d "${TMPDIR:-/tmp}/dobor-jakosci.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -rf "$katalog"' EXIT
nazwa=$(basename "$oryginal")
nazwa=${nazwa%.*}

# Mierzy dssim dla jakości $1 i drukuje "dssim rozmiar".
zmierz() {
  /danaco-nexus/danaco-programs/bin/rm -rf "$katalog/wyj"
  mkdir -p "$katalog/wyj"
  rimage "$koder" -q "$1" -d "$katalog/wyj" --no-progress --quiet "$oryginal" > /dev/null 2>&1 || return 1
  local plik="$katalog/wyj/$nazwa.$rozszerzenie"
  local porownanie="$plik"
  if [ "$rozszerzenie" != "jpg" ]; then
    porownanie="$katalog/wyj/$nazwa.png"
    magick "$plik" "$porownanie" || return 1
  fi
  local wartosc
  wartosc=$(dssim "$oryginal" "$porownanie" | cut -f1)
  echo "$wartosc $(stat -c %s "$plik")"
}

dolna=10
gorna=98
wynik=""
while [ "$dolna" -le "$gorna" ]; do
  srodek=$(((dolna + gorna) / 2))
  pomiar=$(zmierz "$srodek") || { echo "BŁĄD: kodowanie jakości $srodek nie powiodło się" >&2; exit 2; }
  dssim_wartosc=${pomiar% *}
  rozmiar=${pomiar#* }
  if awk -v d="$dssim_wartosc" -v p="$prog" 'BEGIN { exit !(d + 0 <= p + 0) }'; then
    wynik="$srodek $dssim_wartosc $rozmiar"
    gorna=$((srodek - 1))
  else
    dolna=$((srodek + 1))
  fi
done

if [ -z "$wynik" ]; then
  echo "najwyższa sprawdzona jakość 98 nie mieści się w progu dssim $prog" >&2
  exit 1
fi
set -- $wynik
echo "najniższa jakość: $1 (rimage $koder -q $1), dssim $2, rozmiar $3 B, próg $prog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rimage` · danaco-id-0992 · plik `scripts/dobierz-jakosc.sh`
