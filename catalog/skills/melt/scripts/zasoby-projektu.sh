#!/bin/bash
# skill: melt
# danaco-id: danaco-id-1145
# program: melt
# plik: scripts/zasoby-projektu.sh
# Lista plików, których potrzebuje projekt MLT XML (.mlt, .kdenlive), ze stanem OK albo BRAK.
# melt nie zgłasza brakującego pliku błędem: renderuje czarne klatki i ciszę z kodem 0.
# Ścieżki względne liczy od atrybutu root, a gdy go nie ma, od katalogu pliku projektu.
# Użycie: zasoby-projektu.sh projekt.mlt   (kod 1, gdy czegoś brakuje)
set -u
projekt=$1
root=$(grep -o '<mlt [^>]*root="[^"]*"' "$projekt" | sed 's/.*root="//;s/"$//')
[ -n "$root" ] || root=$(dirname "$(readlink -f "$projekt")")
echo "root: $root"
braki=0
while read -r zasob; do
  case "$zasob" in color:*|colour:*|'#'*|0x*|black|'') continue ;; esac
  case "$zasob" in /*) plik=$zasob ;; *) plik=$root/$zasob ;; esac
  if [ -e "$plik" ]; then echo "OK    $plik"; else echo "BRAK  $plik"; braki=1; fi
done < <(grep -o '<property name="resource">[^<]*' "$projekt" | sed 's/.*">//' | sort -u)
exit $braki
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `melt` · danaco-id-1145 · plik `scripts/zasoby-projektu.sh`
