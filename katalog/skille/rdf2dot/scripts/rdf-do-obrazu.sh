#!/bin/bash
# skill: rdf2dot · danaco-id: danaco-id-0205 · program: rdf2dot · plik: scripts/rdf-do-obrazu.sh
# Rysuje graf RDF jako SVG albo PNG: rdf2dot -o do pliku tymczasowego, potem dot z krojem i kierunkiem układu.
set -euo pipefail
if [ "$#" -lt 2 ] || [ "$#" -gt 4 ]; then
  echo "użycie: rdf-do-obrazu.sh PLIK_RDF WYNIK.svg|WYNIK.png [FORMAT_RDF] [TB|LR]" >&2
  exit 64
fi
wejscie=$1
wynik=$2
format=${3:-}
kierunek=${4:-TB}
rodzaj=${wynik##*.}
case "$rodzaj" in svg | png) ;; *) echo "BŁĄD: wynik musi mieć rozszerzenie .svg albo .png" >&2; exit 64 ;; esac
dot_plik=$(mktemp --suffix=.dot)
dziennik=$(mktemp)
trap 'rm -f "$dot_plik" "$dziennik"' EXIT
opcje=()
[ -n "$format" ] && opcje=(-f "$format")
if ! rdf2dot "${opcje[@]}" -o "$dot_plik" "$wejscie" 2> "$dziennik"; then
  tail -n 3 "$dziennik" >&2
  exit 1
fi
dot "-T$rodzaj" "-Grankdir=$kierunek" -Nfontname="Noto Sans" -Efontname="Noto Sans" "$dot_plik" -o "$wynik"
echo "zapisano $wynik (krawędzi: $(grep -c -- '->' "$dot_plik"))"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rdf2dot` · danaco-id-0205 · plik `scripts/rdf-do-obrazu.sh`
