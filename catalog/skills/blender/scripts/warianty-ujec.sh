#!/usr/bin/env bash
# skill: blender
# danaco-id: danaco-id-0006
# program: blender
# plik: scripts/warianty-ujec.sh
#
# Seria wariantów ujęcia w małej rozdzielczości: każdy wiersz kierunki.tsv (nazwa, TAB, opcje ujecie.py)
# to osobny render Cycles; wynik to PNG-i, czasy.tsv (sekundy na wariant), plansza.jpg z podpisami i
# pomiary.tsv z miarami technicznymi (pomiar-ujecia.py). Renderuje po kolei: jeden ciężki proces naraz.
# Użycie: warianty-ujec.sh kierunki.tsv KATALOG [SZERxWYS=480x600] [PROBKI=32]
#   Opcje wspólne dla wszystkich wierszy (np. --etykieta x.png) podaj w zmiennej WSPOLNE.
set -uo pipefail
TSV=${1:?kierunki.tsv}; KAT=${2:?katalog wyjściowy}; ROZ=${3:-480x600}; PR=${4:-32}
TU=$(dirname "$(readlink -f "$0")"); mkdir -p "$KAT"; : > "$KAT/czasy.tsv"
while IFS=$'\t' read -r nazwa opcje; do
  case "$nazwa" in ''|'#'*) continue;; esac
  s=$(date +%s.%N)
  # shellcheck disable=SC2086
  bash "$TU/b8.sh" -P "$TU/ujecie.py" -- ${WSPOLNE:-} $opcje --rozdzielczosc "$ROZ" --probki "$PR" -o "$KAT/$nazwa.png" > "$KAT/$nazwa.log" 2>&1 \
    || { echo "BŁĄD wariantu $nazwa: $KAT/$nazwa.log"; continue; }
  awk -v n="$nazwa" -v s="$s" -v k="$(date +%s.%N)" 'BEGIN { printf "%s\t%.1f\n", n, k - s }' >> "$KAT/czasy.tsv"
done < "$TSV"
cd "$KAT" || exit 1
ls ./*.png >/dev/null 2>&1 || { echo "brak renderów"; exit 1; }
magick montage -label '%t' -font "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf" -pointsize 18 \
  $(cut -f1 czasy.tsv | sed 's/$/.png/') -tile x1 -geometry +8+8 -background '#f4f3f0' plansza.png
magick plansza.png -quality 88 plansza.jpg && rm plansza.png
python-ocena "$TU/pomiar-ujecia.py" $(cut -f1 czasy.tsv | sed 's/$/.png/') > pomiary.tsv
cat czasy.tsv pomiary.tsv
echo "plansza: $KAT/plansza.jpg (obejrzyj Read, potem wybierz wariant)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender` · danaco-id-0006 · plik `scripts/warianty-ujec.sh`
