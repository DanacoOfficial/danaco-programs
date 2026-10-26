#!/bin/sh
# skill: resvg
# danaco-id: danaco-id-0604
# program: resvg
# plik: scripts/wytnij-ikony.sh
# Wycina z arkusza SVG każdy element z atrybutem id (lista z --query-all) do osobnego PNG.
# Użycie: wytnij-ikony.sh arkusz.svg katalog-wynikowy [szerokość] [prefiks-id]
# Prefiks ogranicza eksport do elementów, których id zaczyna się od niego (np. ikona-).
set -eu
[ $# -ge 2 ] || { echo "użycie: $0 arkusz.svg katalog [szerokość] [prefiks-id]" >&2; exit 2; }
arkusz=$1; katalog=$2; szer=${3:-128}; prefiks=${4:-}
mkdir -p "$katalog"
resvg --query-all "$arkusz" 2>/dev/null | cut -d, -f1 | while read -r id; do
  case "$id" in "$prefiks"*) ;; *) continue ;; esac
  resvg --export-id "$id" -w "$szer" "$arkusz" "$katalog/$id.png" 2>/dev/null
  echo "$katalog/$id.png"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `resvg` · danaco-id-0604 · plik `scripts/wytnij-ikony.sh`
