#!/bin/bash
# spis_wtyczek.sh [KATALOG_LV2] - uruchamia każdą wtyczkę LV2 na 1 s szumu (stereo, potem mono) i zapisuje
# wynik do wtyczki.tsv: URI, wejście, kod wyjścia (0 działa, 139 segfault, 5/6 nieobsługiwane porty), komunikat.
# Uwaga: ponad sto segfaultów (komunikaty „zrzut pamięci”, bez plików core na tym serwerze) - uruchamiaj tylko w razie potrzeby.
export LV2_PATH="${1:-/usr/lib/lv2}"
sox -n -r 48000 -c 2 -b 24 st.wav synth 1 pinknoise vol 0.3
sox -n -r 48000 -c 1 -b 24 mo.wav synth 1 pinknoise vol 0.3
: > wtyczki.tsv
lv2ls 2>/dev/null | while read -r u; do
  r=st; timeout 15 lv2apply -i st.wav -o o.wav "$u" >/dev/null 2>e.txt; k=$?
  if [ $k -ne 0 ] && [ $k -ne 139 ] && [ $k -ne 124 ]; then r=mo; timeout 15 lv2apply -i mo.wav -o o.wav "$u" >/dev/null 2>e.txt; k=$?; fi
  printf "%s\t%s\t%s\t%s\n" "$u" $r $k "$(head -c 80 e.txt | tr '\n\t' '  ')" >> wtyczki.tsv
done 2>/dev/null
cut -f3 wtyczki.tsv | sort | uniq -c
