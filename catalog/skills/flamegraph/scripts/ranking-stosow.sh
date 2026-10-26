#!/usr/bin/env bash
# skill: flamegraph · danaco-id-0704 · program: flamegraph · plik: scripts/ranking-stosow.sh
# Ranking funkcji z foldowanych stosów (wiersz: ramka;ramka;… liczba) według czasu własnego.
# Użycie: ranking-stosow.sh stosy.txt [N]   (stosy z: flamegraph … --post-process 'tee stosy.txt')
set -euo pipefail
plik="$1"
ile="${2:-10}"
awk '{
  n = $NF; $NF = ""
  liczba = split($0, ramki, ";")
  f = ramki[liczba]; gsub(/ +$/, "", f)
  wlasne[f] += n; razem += n
} END {
  for (f in wlasne) printf "%6.1f%%  %s\n", 100 * wlasne[f] / razem, f
}' "$plik" | sort -rn | head -n "$ile"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
