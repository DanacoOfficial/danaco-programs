#!/usr/bin/env bash
# skill: rimage
# danaco-id: danaco-id-0992
# program: rimage
# plik: scripts/optymalizuj-zdjecia.sh
# Przetwarza katalog zdjęć rimage do kilku szerokości i formatów oraz drukuje raport rozmiarów.
# Użycie: optymalizuj-zdjecia.sh WEJSCIE WYJSCIE [--szerokosci 800,1600] [--formaty avif,webp,jpg] [--q-jpg 78] [--q-webp 78] [--q-avif 60]
# Nazwy wyników: nazwa-SZEROKOŚĆ.rozszerzenie. Oryginałów nie modyfikuje (zawsze -d).
# Kod wyjścia: 0 sukces, 1 błąd kodowania, 2 błąd użycia.
set -uo pipefail

if [ "$#" -lt 2 ] || [ ! -d "$1" ]; then
  echo "BŁĄD: użycie: optymalizuj-zdjecia.sh WEJSCIE WYJSCIE [opcje]" >&2
  exit 2
fi

wejscie=$1
wyjscie=$2
shift 2
szerokosci=800,1600
formaty=avif,webp,jpg
q_jpg=78
q_webp=78
q_avif=60

while [ "$#" -gt 0 ]; do
  case "$1" in
    --szerokosci) szerokosci=$2; shift 2 ;;
    --formaty) formaty=$2; shift 2 ;;
    --q-jpg) q_jpg=$2; shift 2 ;;
    --q-webp) q_webp=$2; shift 2 ;;
    --q-avif) q_avif=$2; shift 2 ;;
    *) echo "BŁĄD: nieznana opcja $1" >&2; exit 2 ;;
  esac
done

mkdir -p "$wyjscie"
mapfile -d '' zrodla < <(find "$wejscie" -maxdepth 1 -type f \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.webp' -o -iname '*.tif' -o -iname '*.tiff' \) -print0 | sort -z)
if [ "${#zrodla[@]}" -eq 0 ]; then
  echo "BŁĄD: brak zdjęć w $wejscie" >&2
  exit 2
fi

kod=0
IFS=',' read -r -a lista_szerokosci <<< "$szerokosci"
IFS=',' read -r -a lista_formatow <<< "$formaty"
for szerokosc in "${lista_szerokosci[@]}"; do
  for format in "${lista_formatow[@]}"; do
    case "$format" in
      jpg) koder=mozjpeg; jakosc=$q_jpg ;;
      webp) koder=webp; jakosc=$q_webp ;;
      avif) koder=avif; jakosc=$q_avif ;;
      *) echo "BŁĄD: nieznany format $format (jpg, webp, avif)" >&2; exit 2 ;;
    esac
    if ! RUST_LOG=error nice -n 10 rimage "$koder" -q "$jakosc" --resize "${szerokosc}w" --no-upscale --suffix="-$szerokosc" -d "$wyjscie" -t 2 --no-progress --quiet "${zrodla[@]}"; then
      echo "BŁĄD: rimage $koder dla szerokości $szerokosc nie powiódł się" >&2
      kod=1
    fi
  done
done

printf '%-40s %10s\n' plik bajty
find "$wyjscie" -maxdepth 1 -type f -printf '%f %s\n' | sort | while read -r nazwa rozmiar; do
  printf '%-40s %10s\n' "$nazwa" "$rozmiar"
done
razem=$(find "$wyjscie" -maxdepth 1 -type f -printf '%s\n' | awk '{ suma += $1 } END { print suma + 0 }')
echo "razem: $razem B"
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rimage` · danaco-id-0992 · plik `scripts/optymalizuj-zdjecia.sh`
