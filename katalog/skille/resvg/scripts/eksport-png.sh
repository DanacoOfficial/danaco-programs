#!/bin/sh
# skill: resvg
# danaco-id: danaco-id-0604
# program: resvg
# plik: scripts/eksport-png.sh
# Renderuje jeden SVG do PNG w kilku szerokościach (logo-<szerokość>.png) i przerywa, gdy resvg
# zgłosi brak kroju: wtedy napis zniknąłby z PNG bez błędu. Krój ogólny sans-serif mapuje na Noto Sans;
# serif celowo zostaje bez mapowania, bo resvg podstawia go po cichu za każdy nieznaleziony krój.
# Użycie: eksport-png.sh logo.svg katalog-wynikowy 64 256 1024 [...]
set -eu
[ $# -ge 3 ] || { echo "użycie: $0 plik.svg katalog szerokość [szerokość ...]" >&2; exit 2; }
zrodlo=$1; katalog=$2; shift 2
nazwa=$(basename "$zrodlo" .svg)
mkdir -p "$katalog"
dziennik=$(mktemp "${TMPDIR:-/tmp}/eksport-png.XXXXXX")
trap 'rm -f "$dziennik"' EXIT
for szer in "$@"; do
  resvg --sans-serif-family "Noto Sans" -w "$szer" \
    "$zrodlo" "$katalog/$nazwa-$szer.png" 2>"$dziennik"
  if grep -q "No match for" "$dziennik"; then
    grep "No match for" "$dziennik" >&2
    echo "$zrodlo: brak kroju, napis zniknąłby z PNG; wskaż krój (--use-font-file) albo zamień tekst na krzywe" >&2
    exit 1
  fi
  echo "$katalog/$nazwa-$szer.png"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `resvg` · danaco-id-0604 · plik `scripts/eksport-png.sh`
