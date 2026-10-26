#!/usr/bin/env bash
# skill: zopflipng
# danaco-id: danaco-id-0998
# program: zopflipng
# plik: scripts/prekompresja-gz.sh
# Tworzy pliki .gz (zopfli) obok zasobów statycznych katalogu i sprawdza ich poprawność.
# Użycie: prekompresja-gz.sh KATALOG [ITERACJE]   (domyślnie 15 iteracji zopfli)
# Rozszerzenia: html, css, js, mjs, json, svg, xml, txt, map. Pliki poniżej 150 B są pomijane.
# Kod wyjścia: 0 wszystkie pliki poprawne, 1 błąd kompresji, 2 błąd użycia.
set -uo pipefail

if [ "$#" -lt 1 ] || [ ! -d "$1" ]; then
  echo "BŁĄD: użycie: prekompresja-gz.sh KATALOG [ITERACJE]" >&2
  exit 2
fi

katalog=$1
iteracje=${2:-15}
razem_przed=0
razem_po=0
bledy=0

printf '%-40s %10s %10s\n' plik bajty gz
while IFS= read -r -d '' plik; do
  rozmiar=$(stat -c %s "$plik")
  if [ "$rozmiar" -lt 150 ]; then
    continue
  fi
  /danaco-nexus/danaco-programs/bin/rm -f "$plik.gz"
  if ! zopfli "--i$iteracje" "$plik" > /dev/null 2>&1 || ! gzip -t "$plik.gz" 2> /dev/null; then
    echo "BŁĄD: kompresja $plik nie powiodła się" >&2
    bledy=$((bledy + 1))
    continue
  fi
  po=$(stat -c %s "$plik.gz")
  printf '%-40s %10s %10s\n' "$(basename "$plik")" "$rozmiar" "$po"
  razem_przed=$((razem_przed + rozmiar))
  razem_po=$((razem_po + po))
done < <(find "$katalog" -type f \( -name '*.html' -o -name '*.css' -o -name '*.js' -o -name '*.mjs' -o -name '*.json' -o -name '*.svg' -o -name '*.xml' -o -name '*.txt' -o -name '*.map' \) -print0 | sort -z)

echo "razem: $razem_przed B -> $razem_po B"
[ "$bledy" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zopflipng` · danaco-id-0998 · plik `scripts/prekompresja-gz.sh`
