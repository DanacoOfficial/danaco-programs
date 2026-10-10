#!/usr/bin/env bash
# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/kontrola-wyniku.sh
# Kontrola PDF ze składu: preflight druku, kroje, ramki stron i podgląd PNG do obejrzenia (Read).
# Użycie: kontrola-wyniku.sh plik.pdf [spad_mm] [dpi_podgladu]   (podgląd: plik-podglad-N.png obok pliku)
set -euo pipefail
[ $# -ge 1 ] || { echo "użycie: $0 plik.pdf [spad_mm] [dpi_podgladu]" >&2; exit 2; }
pdf=$(realpath "$1"); spad=${2:-3}; dpi=${3:-60}
baza=${pdf%.pdf}
kod=0
raport=$(mktemp)
trap 'rm -f "$raport"' EXIT
danaco-preflight "$pdf" --spad-min "$spad" --dpi-min 300 --tac-max 300 --tac-dokladny > "$raport" || kod=$?
cat "$raport"
if grep -q 'TAC (szczyt) powyżej' "$raport"; then
  echo "uwaga: szczyt TAC 400% pochodzi ze znaczników cięcia (kolor pasowania), poza TrimBox; pokrycie treści sprawdź eksportem bez znaczników"
fi
pdffonts "$pdf" | awk 'NR > 2 && $(NF-4) != "yes" { print "kroj nieosadzony: " $1; n++ } END { exit n > 0 }' || kod=1
pdfinfo -box "$pdf" | grep -E '^(Pages|MediaBox|TrimBox|BleedBox)'
pdftoppm -r "$dpi" -png "$pdf" "$baza-podglad"
ls "$baza"-podglad-*.png
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/kontrola-wyniku.sh`
