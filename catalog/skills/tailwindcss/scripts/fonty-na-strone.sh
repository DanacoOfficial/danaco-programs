#!/usr/bin/env bash
# skill: tailwindcss
# danaco-id: danaco-id-1246
# program: tailwindcss
# plik: scripts/fonty-na-strone.sh
# Przycina krój do polskiego zestawu znaków, zapisuje WOFF2 i dopisuje blok @font-face do pliku CSS.
# Użycie: fonty-na-strone.sh RODZINA KROJ.ttf "ZAKRES_GRUBOSCI" KATALOG_WYNIKU
# Przykład: fonty-na-strone.sh Figtree "/danaco-nexus/danaco-programs/assets/kroje/Figtree[wght].ttf" "300 800" fonty
set -euo pipefail

if [ "$#" -ne 4 ]; then
  echo "Użycie: $0 RODZINA KROJ.ttf \"ZAKRES_GRUBOSCI\" KATALOG_WYNIKU" >&2
  exit 2
fi
rodzina=$1
kroj=$2
grubosci=$3
katalog=$4
zakres_pl="U+0020-007E,U+00A0,U+00D3,U+00F3,U+0104-0107,U+0118-0119,U+0141-0144,U+015A-015B,U+0179-017C,U+2013-2014,U+201C-201E,U+2026,U+20AC"

mkdir -p "$katalog"
plik=$(echo "$rodzina" | tr '[:upper:] ' '[:lower:]-')
wynik="$katalog/$plik.woff2"
pyftsubset "$kroj" --unicodes="$zakres_pl" --layout-features+=tnum,lnum,case --flavor=woff2 \
  --no-ignore-missing-unicodes --output-file="$wynik"
cat >> "$katalog/fonty.css" <<CSS
@font-face {
  font-family: "$rodzina";
  src: url("$plik.woff2") format("woff2");
  font-weight: $grubosci;
  font-display: swap;
}
CSS
echo "$wynik: $(stat -c %s "$wynik") B"

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tailwindcss` · danaco-id-1246 · plik `scripts/fonty-na-strone.sh`
