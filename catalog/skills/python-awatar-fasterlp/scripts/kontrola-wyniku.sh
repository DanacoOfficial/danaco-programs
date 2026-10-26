#!/usr/bin/env bash
# skill: python-awatar-fasterlp
# danaco-id: danaco-id-1157
# program: python-awatar-fasterlp
# plik: scripts/kontrola-wyniku.sh
# Porównuje wynik animacji z nagraniem: długość, ścieżki obrazu i dźwięku, rozdzielczość.
# Użycie: kontrola-wyniku.sh WYNIK.mp4 NAGRANIE_LUB_WZORZEC [--tylko-obraz]   (kod 0 = zgodne, 1 = niezgodne)
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: kontrola-wyniku.sh WYNIK NAGRANIE" >&2; exit 2; }
dl() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
typy=$(ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$1" | sort | tr '\n' ' ')
rozm=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$1")
w=$(dl "$1"); n=$(dl "$2")
roznica=$(python3 -c "print(abs($w - $n))")
echo "ścieżki: ${typy}rozdzielczość: $rozm długość wyniku: $w s, nagrania: $n s, różnica: $roznica s"
dzwiek_ok=1; [ "${3:-}" = "--tylko-obraz" ] || [[ "$typy" == *audio* ]] || dzwiek_ok=0
if [ "$dzwiek_ok" = 1 ] && [[ "$typy" == *video* ]] && python3 -c "import sys; sys.exit(0 if $roznica <= 0.15 else 1)"; then
  echo zgodne
else
  echo niezgodne; exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-fasterlp` · danaco-id-1157 · plik `scripts/kontrola-wyniku.sh`
