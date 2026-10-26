#!/bin/bash
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/pomiar-zbioru.sh
# Mierzy, jak liczba próbek i opcje generatora wpływają na odrzucanie poprawnych danych.
# Dla każdej liczby próbek (1, 3, 12, 40, 100) i każdego z ZIAREN (domyślnie 5) generuje typy,
# a potem sprawdza 200 świeżych odpowiedzi z innego ziarna konwerterem TypeScript.
# Wypisuje średnią, minimum i maksimum odrzuconych odpowiedzi z 200.
# Użycie: pomiar-zbioru.sh KATALOG [PLIK_POPRAWEK] [LICZBA_ZIAREN]
set -euo pipefail
skrypty=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
katalog=${1:?podaj katalog roboczy}
poprawki=${2:-}
ziarna=${3:-5}
mkdir -p "$katalog"
python3 -I "$skrypty/generuj-probki.py" "$katalog/swieze" -n 400 --ziarno 999 > /dev/null

odrzucone() {
  local wynik
  wynik=$(node "$skrypty/pomiar-odrzucen.mjs" "$1" Faktura "$katalog/swieze" || true)
  printf '%s\n' "$wynik" | sed -E 's/.*"odrzucone":([0-9]+).*/\1/'
}

podsumuj() {
  awk -v nazwa="$1" '{s += $1; if (NR == 1 || $1 < mn) mn = $1; if (NR == 1 || $1 > mx) mx = $1}
    END {printf "%-36s %8.1f %6d %6d\n", nazwa, s / NR, mn, mx}'
}

printf '%-36s %8s %6s %6s   (odrzucone z 400 świeżych, %s ziaren)\n' "wariant" "średnio" "min" "max" "$ziarna"
for n in 1 3 12 40 100; do
  : > "$katalog/domyslne.txt"
  : > "$katalog/bez-enum.txt"
  : > "$katalog/dopracowane.txt"
  for ziarno in $(seq 1 "$ziarna"); do
    python3 -I "$skrypty/generuj-probki.py" "$katalog/p" -n "$n" --ziarno "$ziarno" > /dev/null
    quicktype "$katalog"/p/*.json -l ts --top-level Faktura --quiet -o "$katalog/w.ts"
    odrzucone "$katalog/w.ts" >> "$katalog/domyslne.txt"
    quicktype "$katalog"/p/*.json -l ts --top-level Faktura --quiet --no-enums -o "$katalog/w.ts"
    odrzucone "$katalog/w.ts" >> "$katalog/bez-enum.txt"
    if [ -n "$poprawki" ] && [ "$n" -ge 12 ]; then
      "$skrypty/zbuduj-typy.sh" -p "$katalog/p" -t Faktura -o "$katalog/kontrakt" -d "$poprawki" -l ts > /dev/null
      odrzucone "$katalog/kontrakt/faktura.gen.ts" >> "$katalog/dopracowane.txt"
    fi
  done
  podsumuj "$n próbek, ustawienia domyślne" < "$katalog/domyslne.txt"
  podsumuj "$n próbek, --no-enums" < "$katalog/bez-enum.txt"
  if [ -s "$katalog/dopracowane.txt" ]; then
    podsumuj "$n próbek, schemat dopracowany" < "$katalog/dopracowane.txt"
  fi
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/pomiar-zbioru.sh`
