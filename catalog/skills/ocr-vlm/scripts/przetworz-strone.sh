#!/bin/bash
# skill: ocr-vlm
# danaco-id: danaco-id-0422
# program: ocr-vlm
# plik: scripts/przetworz-strone.sh
# przetworz-strone.sh: lancuch OCR dla jednej albo wielu stron (obraz lub PDF):
#   1. (PDF) pdftoppm -r 300 -png - rozbicie na strony PNG
#   2. wykrycie i korekta obrotu strony (tesseract --psm 0 + magick -rotate)
#   3. odczyt tresci: ocr-vlm --model $MODEL
#   4. odczyt porownawczy: tesseract -l pol (do kontroli liczb, przepis nizej)
#   5. sprawdz-liczby.py (roznice w ciagach cyfr) i wykryj-petle.py (zapetlenie modelu)
# Wynik w KATALOG_WYNIKOW/: NN.png (strona po korekcie obrotu), NN.ocr-vlm.txt,
# NN.tesseract.txt, NN.uwagi.txt (ostrzezenia, puste = brak zastrzezen).
#
# Uzycie: przetworz-strone.sh [--model szybki|tabele|dokladny] [--tokeny N] WEJSCIE KATALOG_WYNIKOW
#   WEJSCIE: plik PDF albo pojedynczy obraz (PNG/JPG)
set -euo pipefail
SKRYPTY="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
model=szybki tokeny=4096
while [ $# -gt 2 ]; do
  case "$1" in
    --model) model="$2"; shift 2 ;;
    --tokeny) tokeny="$2"; shift 2 ;;
    *) echo "przetworz-strone.sh: nieznana opcja $1" >&2; exit 2 ;;
  esac
done
[ $# -eq 2 ] || { echo "Uzycie: przetworz-strone.sh [--model M] [--tokeny N] WEJSCIE KATALOG_WYNIKOW" >&2; exit 2; }
wejscie="$1" wyniki="$2"
mkdir -p "$wyniki"

# 1. PDF -> strony PNG (300 dpi); obraz pojedynczy -> kopia jako strona 1
case "$wejscie" in
  *.pdf|*.PDF) pdftoppm -r 300 -png "$wejscie" "$wyniki/surowa" ;;
  *) cp "$wejscie" "$wyniki/surowa-1.png" ;;
esac

for surowa in "$wyniki"/surowa-*.png; do
  [ -e "$surowa" ] || continue
  nr=$(echo "$surowa" | grep -oE '[0-9]+' | tail -1)
  strona="$wyniki/$nr.png"

  # 2. obrot: tesseract --psm 0 wykrywa kat, magick -rotate poprawia (0 = bez zmian)
  kat=$(tesseract "$surowa" - --psm 0 2>/dev/null | awk -F': ' '/^Rotate:/{print $2}')
  kat="${kat:-0}"
  if [ "$kat" != "0" ]; then
    magick "$surowa" -rotate "$kat" "$strona"
    echo "strona $nr: obrocono o $kat stopni" >&2
  else
    cp "$surowa" "$strona"
  fi

  # 3. ocr-vlm (model glowny)
  ocr-vlm --model "$model" --tokeny "$tokeny" "$strona" > "$wyniki/$nr.ocr-vlm.txt" 2>"$wyniki/$nr.ocr-vlm.stderr"

  # 4. tesseract - drugi silnik do porownania (zwlaszcza liczb)
  tesseract "$strona" - -l pol > "$wyniki/$nr.tesseract.txt" 2>/dev/null || true

  # 5. kontrole automatyczne - ostrzezenia, nie przerywaja przetwarzania
  uwagi="$wyniki/$nr.uwagi.txt"
  : > "$uwagi"
  python3 "$SKRYPTY/wykryj-petle.py" "$wyniki/$nr.ocr-vlm.txt" 2>>"$uwagi" || true
  python3 "$SKRYPTY/sprawdz-liczby.py" "$wyniki/$nr.ocr-vlm.txt" "$wyniki/$nr.tesseract.txt" \
    >> "$uwagi" 2>&1 || true

  rm -f "$surowa"
  if [ -s "$uwagi" ]; then
    echo "strona $nr: sprawdz $uwagi" >&2
  fi
done
echo "Gotowe: $wyniki" >&2

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocr-vlm` · danaco-id-0422 · plik `scripts/przetworz-strone.sh`
