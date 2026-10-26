#!/usr/bin/env bash
# skill: joern-parse
# danaco-id: danaco-id-0067
# program: joern-parse
# plik: scripts/zbuduj-cpg.sh
# Buduje graf CPG z katalogu ze źródłami i podaje rozmiar pliku wynikowego.
# Użycie: zbuduj-cpg.sh KATALOG [WYJSCIE] [JEZYK]; domyślnie WYJSCIE=cpg.bin, język wybiera joern-parse
katalog="${1:?podaj katalog ze źródłami}"
wyjscie="${2:-cpg.bin}"
jezyk="${3:-}"
argumenty=("$katalog" -o "$wyjscie")
if [ -n "$jezyk" ]; then
  argumenty+=(--language "$jezyk")
fi
joern-parse "${argumenty[@]}" < /dev/null || exit 1
if [ ! -s "$wyjscie" ]; then
  echo "BŁĄD: plik $wyjscie nie powstał albo jest pusty" >&2
  exit 1
fi
echo "cpg-zapisany: $wyjscie ($(stat -c %s "$wyjscie") B)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `joern-parse` · danaco-id-0067 · plik `scripts/zbuduj-cpg.sh`
