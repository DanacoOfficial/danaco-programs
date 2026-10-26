#!/usr/bin/env bash
# skill: pygmentize
# danaco-id: danaco-id-0828
# program: pygmentize
# plik: scripts/rozpoznaj-jezyk.sh
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "użycie: rozpoznaj-jezyk.sh PLIK" >&2
  exit 2
fi

plik="$1"

if [ ! -f "$plik" ]; then
  echo "brak pliku: $plik" >&2
  exit 1
fi

z_nazwy="$(pygmentize -N "$plik" 2>/dev/null || true)"
z_tresci="$(pygmentize -C < "$plik" 2>/dev/null || true)"

if [ -z "$z_nazwy" ]; then
  z_nazwy="nieustalony"
fi

if [ -z "$z_tresci" ]; then
  z_tresci="nieustalony"
fi

echo "z nazwy: $z_nazwy"
echo "z treści: $z_tresci"

if [ "$z_nazwy" = "text" ]; then
  echo "uwaga: nazwa pliku nie wskazuje języka; podaj jawnie opcję -l"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pygmentize` · danaco-id-0828 · plik `scripts/rozpoznaj-jezyk.sh`
