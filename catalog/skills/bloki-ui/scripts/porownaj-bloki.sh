#!/usr/bin/env bash
# skill: bloki-ui
# danaco-id: danaco-id-1063
# program: bloki-ui
# plik: scripts/porownaj-bloki.sh
# Porównuje kilka wariantów tej samej sekcji (bloki HTML): każdy dostaje te same tokeny, zrzuty w 375, 768 i 1280 px
# i pomiar. Wynik: tabela błędów, ostrzeżeń i najsłabszego kontrastu oraz arkusz obok siebie (arkusz-1280.png, arkusz-375.png)
# do obejrzenia narzędziem Read. Wariant z błędami pomiaru odpada przed oceną wzrokową.
# Użycie: porownaj-bloki.sh [--tokeny PLIK.css] [--katalog WYNIKI] BLOK.html BLOK.html...
set -euo pipefail

skill=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tokeny="$skill/assets/tokeny.css"
katalog=porownanie
bloki=()
while [ "$#" -gt 0 ]; do
  case "$1" in
    --tokeny) tokeny=$2; shift 2 ;;
    --katalog) katalog=$2; shift 2 ;;
    -*) echo "Nieznana opcja: $1" >&2; exit 2 ;;
    *) bloki+=("$1"); shift ;;
  esac
done
if [ "${#bloki[@]}" -lt 2 ]; then
  echo "Podaj co najmniej dwa warianty (pliki HTML)." >&2
  exit 2
fi
mkdir -p "$katalog"
katalog=$(cd "$katalog" && pwd)
python=/danaco-nexus/danaco-programs/code/python/srodowiska/dane/bin/python

printf '%-34s %7s %12s %10s %s\n' wariant bledy ostrzezenia "min WCAG" "wysokosc375"
n=0
pliki_1280=()
pliki_375=()
for b in "${bloki[@]}"; do
  n=$((n + 1))
  nazwa=$(basename "$b" .html)
  "$skill/scripts/podglad-bloku.sh" "$b" --tokeny "$tokeny" --katalog "$katalog" --nazwa "$nazwa" > "$katalog/$nazwa.txt" 2>&1 || true
  bledy=$(grep -o 'Razem błędów: [0-9]*' "$katalog/$nazwa.txt" | grep -o '[0-9]*$' || echo "?")
  ostrz=$(grep -c 'ostrzeżenie:' "$katalog/$nazwa.txt" || true)
  kontrast=$(grep -o 'najsłabszy kontrast: [0-9.]*' "$katalog/$nazwa.txt" | grep -o '[0-9.]*$' | sort -n | head -1 || true)
  wysokosc=$(grep -m1 'wysokość strony' "$katalog/$nazwa.txt" | grep -o 'wysokość strony: [0-9]*' | grep -o '[0-9]*$' || true)
  printf '%-34s %7s %12s %10s %s\n' "$nazwa" "${bledy:-?}" "${ostrz:-0}" "${kontrast:--}" "${wysokosc:--}"
  pliki_1280+=("$katalog/$nazwa-1280.png")
  pliki_375+=("$katalog/$nazwa-375.png")
done
"$python" "$skill/scripts/kolumny.py" "$katalog/arkusz-1280.png" 640 "${pliki_1280[@]}" > /dev/null
"$python" "$skill/scripts/kolumny.py" "$katalog/arkusz-375.png" 300 "${pliki_375[@]}" > /dev/null
echo "Arkusze do obejrzenia: $katalog/arkusz-1280.png, $katalog/arkusz-375.png"
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bloki-ui` · danaco-id-1063 · plik `scripts/porownaj-bloki.sh`
