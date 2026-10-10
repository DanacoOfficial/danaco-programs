#!/bin/bash
# skill: ocrmypdf
# danaco-id: danaco-id-0423
# program: ocrmypdf
# plik: scripts/pomiar-silnikow.sh
#
# Pomiar CER i czasu na stronę: Tesseract (ocrmypdf), paddleocr, ocr-vlm na stronach strona-N.png z wzorcami wzorzec-N.txt
# (powstają w generuj-skany-proby.py). Wynik: TSV silnik, strona, CER %, czas s oraz średnie na końcu.
# Użycie: pomiar-silnikow.sh KATALOG_SKANOW KATALOG_WYNIKOW [silnik ...]   (silniki: tesseract paddleocr ocr-vlm)
# Wątki: OMP_NUM_THREADS (domyślnie 8). Modele AI na współdzielonym serwerze uruchamiaj przez ciezka-proba.sh.
set -euo pipefail
skany=$(readlink -f "$1"); wynik=$2; shift 2
silniki=${*:-tesseract paddleocr ocr-vlm}
katalog=$(dirname "$(readlink -f "$0")")
watki=${OMP_NUM_THREADS:-8}
mkdir -p "$wynik"; wynik=$(readlink -f "$wynik")
liczba=$(ls "$skany"/strona-*.png | wc -l)
tsv="$wynik/pomiar.tsv"
printf 'silnik\tstrona\tcer_proc\tczas_s\n' > "$tsv"

zapisz() { # silnik strona plik_tekstu czas
  local cer; cer=$(python3 "$katalog/cer.py" "$skany/wzorzec-$2.txt" "$3" | cut -f1)
  printf '%s\t%s\t%s\t%s\n' "$1" "$2" "$cer" "$4" >> "$tsv"
}
czas() { local s; s=$(date +%s.%N); "$@" > /dev/null 2>&1 || true; echo "$(date +%s.%N) - $s" | bc -l | xargs printf '%.1f'; }

for silnik in $silniki; do
  case $silnik in
    tesseract)
      for n in $(seq 1 "$liczba"); do
        t=$(czas ocrmypdf -l pol --jobs 1 --sidecar "$wynik/tesseract-$n.txt" "$skany/strona-$n.png" "$wynik/tesseract-$n.pdf")
        zapisz tesseract "$n" "$wynik/tesseract-$n.txt" "$t"
      done ;;
    paddleocr)
      R="--lang pl --enable_mkldnn False --use_doc_orientation_classify True --use_doc_unwarping False --cpu_threads $watki"
      mkdir -p "$wynik/wejscie-paddle"; ln -sf "$skany"/strona-*.png "$wynik/wejscie-paddle/"
      t=$(czas paddleocr ocr -i "$wynik/wejscie-paddle" $R --save_path "$wynik/paddle")
      for n in $(seq 1 "$liczba"); do
        jq -r '.rec_texts | join(" ")' "$wynik/paddle/strona-${n}_res.json" > "$wynik/paddleocr-$n.txt"
        zapisz paddleocr "$n" "$wynik/paddleocr-$n.txt" "$(echo "$t / $liczba" | bc -l | xargs printf '%.1f')"
      done ;;
    ocr-vlm)
      for n in $(seq 1 "$liczba"); do
        s=$(date +%s.%N)
        timeout 1500 ocr-vlm --watki "$watki" --tokeny 1500 "$skany/strona-$n.png" > "$wynik/ocr-vlm-$n.txt" 2>/dev/null || true
        t=$(echo "$(date +%s.%N) - $s" | bc -l | xargs printf '%.1f')
        zapisz ocr-vlm "$n" "$wynik/ocr-vlm-$n.txt" "$t"
      done ;;
  esac
done

column -t -s $'\t' "$tsv"
echo "--- średnia"
awk -F'\t' 'NR>1 {c[$1]+=$3; t[$1]+=$4; n[$1]++} END {for (s in c) printf "%s\tCER %.2f %%\t%.1f s/stronę\n", s, c[s]/n[s], t[s]/n[s]}' "$tsv" | sort -t' ' -k2 -n

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocrmypdf` · danaco-id-0423 · plik `scripts/pomiar-silnikow.sh`
