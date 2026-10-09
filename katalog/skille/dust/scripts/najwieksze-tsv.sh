#!/usr/bin/env bash
# skill: dust
# danaco-id: danaco-id-1217
# program: dust
# plik: scripts/najwieksze-tsv.sh
# Ranking największych plików albo katalogów jako TSV „bajty<TAB>ścieżka”, malejąco, bez pasków i kolorów.
# Rozmiar to zajętość na dysku (bloki), tak jak w du. Ścieżki ze spacjami i polskimi znakami są zachowane.
# Użycie: najwieksze-tsv.sh KATALOG [N] [pliki|katalogi] ; domyślnie N=10, pliki
set -euo pipefail
katalog="${1:?podaj katalog}"
ile="${2:-10}"
rodzaj="${3:-pliki}"
[ -d "$katalog" ] || { echo "BŁĄD: $katalog nie jest katalogiem" >&2; exit 2; }
[[ "$ile" =~ ^[1-9][0-9]*$ ]] || { echo "BŁĄD: N musi być liczbą dodatnią" >&2; exit 2; }
case "$rodzaj" in
  pliki) filtr=(-F) ;;
  katalogi) filtr=(-D) ;;
  *) echo "BŁĄD: rodzaj to pliki albo katalogi" >&2; exit 2 ;;
esac
korzen="$(cd "$katalog" && pwd)"
dust -j -o b -x -n "$((ile + 1))" "${filtr[@]}" "$korzen" 2>/dev/null \
  | jq -r --arg korzen "$korzen" '.. | objects | select(.name? and .name != $korzen)
      | [(.size | rtrimstr("B") | tonumber), .name] | @tsv' \
  | sort -t $'\t' -k1,1nr | head -n "$ile"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dust` · danaco-id-1217 · plik `scripts/najwieksze-tsv.sh`
