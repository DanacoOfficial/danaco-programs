#!/usr/bin/env bash
# skill: pygmentize
# danaco-id: danaco-id-0828
# program: pygmentize
# plik: scripts/kod-do-strony.sh
set -euo pipefail

if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
  echo "użycie: kod-do-strony.sh PLIK_KODU WYJŚCIE.html [STYL]" >&2
  exit 2
fi

plik="$1"
wyjscie="$2"
styl="${3:-monokai}"

if [ ! -f "$plik" ]; then
  echo "brak pliku: $plik" >&2
  exit 1
fi

opcje_jezyka=()
if [ -n "${JEZYK:-}" ]; then
  opcje_jezyka=(-l "$JEZYK")
fi

pygmentize "${opcje_jezyka[@]}" -f html -O "full,style=$styl" -o "$wyjscie" "$plik"

if [ ! -s "$wyjscie" ]; then
  echo "pusty wynik: $wyjscie" >&2
  exit 1
fi

rozmiar="$(wc -c < "$wyjscie" | tr -d '[:space:]')"
echo "zapisano $wyjscie ($rozmiar bajtów)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pygmentize` · danaco-id-0828 · plik `scripts/kod-do-strony.sh`
