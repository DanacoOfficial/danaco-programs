#!/usr/bin/env bash
# skill: global
# danaco-id: danaco-id-0717
# program: global
# plik: scripts/szukaj-symbolu.sh
# Buduje indeks GNU GLOBAL w katalogu tymczasowym (źródła zostają nietknięte, także tylko do odczytu)
# i wypisuje definicje oraz odwołania wskazanego symbolu wraz z liczbą trafień.
# Użycie: szukaj-symbolu.sh KATALOG_ZRODEL SYMBOL
# Kody wyjścia: 0 znaleziono definicję, 1 brak definicji, 2 błąd użycia.
set -euo pipefail

zrodla=${1:-}
symbol=${2:-}
if [ ! -d "$zrodla" ] || [ -z "$symbol" ]; then
  echo "BŁĄD: użycie: szukaj-symbolu.sh KATALOG_ZRODEL SYMBOL" >&2
  exit 2
fi
zrodla=$(cd "$zrodla" && pwd)

baza=$(mktemp -d)
trap 'rm -r "$baza"' EXIT

GTAGSLABEL=native-ctags gtags -C "$zrodla" "$baza"
export GTAGSROOT=$zrodla GTAGSDBPATH=$baza

definicje=$(global -x "$symbol" || true)
odwolania=$(global -rx "$symbol" || true)
echo "definicje: $(printf '%s' "$definicje" | grep -c . || true)"
[ -n "$definicje" ] && printf '%s\n' "$definicje"
echo "odwołania: $(printf '%s' "$odwolania" | grep -c . || true)"
[ -n "$odwolania" ] && printf '%s\n' "$odwolania"
[ -n "$definicje" ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `global` · danaco-id-0717 · plik `scripts/szukaj-symbolu.sh`
