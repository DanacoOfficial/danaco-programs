#!/usr/bin/env bash
# skill: transparent-background
# danaco-id: danaco-id-0996
# program: transparent-background
# plik: scripts/ocen-maske.sh
# Ocenia maskę alfa wyniku transparent-background: odsetek pikseli półprzezroczystych, zgodność z drugą maską (IoU)
# i podgląd na kontrastowym tle.
# Użycie: ocen-maske.sh WYNIK_RGBA.png [DRUGI_RGBA.png] [--kontrola PODGLAD.jpg]
# Kod wyjścia: 0 maska w normie, 1 mgła (powyżej 5% półprzezroczystych) lub spór modeli (IoU poniżej 0,8), 2 błąd użycia.
set -uo pipefail

pliki=()
kontrola=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --kontrola) kontrola=$2; shift 2 ;;
    *) pliki+=("$1"); shift ;;
  esac
done

if [ "${#pliki[@]}" -lt 1 ] || [ "${#pliki[@]}" -gt 2 ] || [ ! -f "${pliki[0]}" ]; then
  echo "BŁĄD: użycie: ocen-maske.sh WYNIK_RGBA.png [DRUGI_RGBA.png] [--kontrola PODGLAD.jpg]" >&2
  exit 2
fi

katalog=$(mktemp -d "${TMPDIR:-/tmp}/ocena-maski.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -rf "$katalog"' EXIT

kod=0
polprzezroczyste=$(magick "${pliki[0]}" -alpha extract -fx '(u>0.02&&u<0.98)?1:0' -format '%[fx:mean*100]' info:)
printf 'półprzezroczyste piksele: %.2f%%\n' "$polprzezroczyste"
if awk -v p="$polprzezroczyste" 'BEGIN { exit !(p > 5) }'; then
  echo "werdykt: mgła (powyżej 5%): spróbuj trybu base i oceń na kontrastowym tle"
  kod=1
else
  echo "werdykt: krawędzie w normie (do 5% półprzezroczystych)"
fi

if [ "${#pliki[@]}" -eq 2 ]; then
  magick "${pliki[0]}" -alpha extract -threshold 50% "$katalog/a.png"
  magick "${pliki[1]}" -alpha extract -threshold 50% "$katalog/b.png"
  czesc=$(magick "$katalog/a.png" "$katalog/b.png" -compose multiply -composite -format '%[fx:mean]' info:)
  suma=$(magick "$katalog/a.png" "$katalog/b.png" -compose lighten -composite -format '%[fx:mean]' info:)
  iou=$(awk -v c="$czesc" -v s="$suma" 'BEGIN { printf "%.3f", (s > 0 ? c / s : 0) }')
  echo "zgodność masek (IoU): $iou"
  if awk -v i="$iou" 'BEGIN { exit !(i < 0.8) }'; then
    echo "werdykt: spór modeli (IoU poniżej 0,8): obejrzyj oba wyniki i wybierz ręcznie"
    kod=1
  fi
fi

if [ -n "$kontrola" ]; then
  magick \( "${pliki[0]}" -background '#ff00ff' -flatten \) \( "${pliki[0]}" -background '#00c000' -flatten \) +append "$kontrola"
  echo "podgląd na purpurze i zieleni: $kontrola"
fi
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `transparent-background` · danaco-id-0996 · plik `scripts/ocen-maske.sh`
