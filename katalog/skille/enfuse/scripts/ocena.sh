#!/bin/bash
# skill: enfuse
# danaco-id: danaco-id-0963
# program: enfuse
# plik: scripts/ocena.sh
# Liczby do oceny fuzji: średnia jasność 0-255, odsetek pikseli wypalonych (>99%) i zaczernionych (<3%),
# kontrast (odchylenie jasności) i liczba kanałów pliku. Kanał alfa jest pomijany w pomiarze.
#   ocena.sh PLIK...
set -euo pipefail
export LC_ALL=C
for plik in "$@"; do
  szary=(magick "$plik" -alpha off -colorspace Gray)
  jasnosc=$("${szary[@]}" -format '%[fx:round(mean*255)]' info:)
  wypalone=$("${szary[@]}" -threshold 99% -format '%[fx:mean*100]' info:)
  czarne=$("${szary[@]}" -negate -threshold 97% -format '%[fx:mean*100]' info:)
  kontrast=$("${szary[@]}" -format '%[fx:standard_deviation*255]' info:)
  kanaly=$(magick identify -format '%[channels]' "$plik" | awk '{print $1}')
  printf '%s jasnosc=%s wypalone=%.2f%% czarne=%.2f%% kontrast=%.1f kanaly=%s\n' \
    "$plik" "$jasnosc" "$wypalone" "$czarne" "$kontrast" "$kanaly"
done
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `enfuse` · danaco-id-0963 · plik `scripts/ocena.sh`
