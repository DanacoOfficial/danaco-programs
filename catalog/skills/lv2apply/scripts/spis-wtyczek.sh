#!/bin/bash
# skill: lv2apply
# danaco-id: danaco-id-0509
# program: lv2apply
# plik: scripts/spis-wtyczek.sh
#
# Uruchamia każdą wtyczkę LV2 widoczną dla lv2ls na 1 s szumu (najpierw stereo, przy błędzie portów mono)
# i zapisuje wynik do wtyczki.tsv w bieżącym katalogu: URI, wejście, kod wyjścia, komunikat. Kody: 0 działa,
# 139 błąd ochrony pamięci, 5 i 6 nieobsługiwane porty. Trwa około 4 minut i zostawia ponad sto komunikatów
# o zrzucie pamięci, więc uruchamiaj tylko w razie potrzeby. Użycie: spis-wtyczek.sh [KATALOG_LV2]

export LV2_PATH="${1:-/usr/lib/lv2}"
limit_sekund=15

sox -n -r 48000 -c 2 -b 24 st.wav synth 1 pinknoise vol 0.3
sox -n -r 48000 -c 1 -b 24 mo.wav synth 1 pinknoise vol 0.3
: > wtyczki.tsv

lv2ls 2>/dev/null | while read -r uri; do
  wejscie=st
  timeout "$limit_sekund" lv2apply -i st.wav -o o.wav "$uri" > /dev/null 2> e.txt
  kod=$?
  if [ "$kod" -ne 0 ] && [ "$kod" -ne 139 ] && [ "$kod" -ne 124 ]; then
    wejscie=mo
    timeout "$limit_sekund" lv2apply -i mo.wav -o o.wav "$uri" > /dev/null 2> e.txt
    kod=$?
  fi
  printf '%s\t%s\t%s\t%s\n' "$uri" "$wejscie" "$kod" "$(head -c 80 e.txt | tr '\n\t' '  ')" >> wtyczki.tsv
done 2> /dev/null

cut -f 3 wtyczki.tsv | sort | uniq -c

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lv2apply` · danaco-id-0509 · plik `scripts/spis-wtyczek.sh`
