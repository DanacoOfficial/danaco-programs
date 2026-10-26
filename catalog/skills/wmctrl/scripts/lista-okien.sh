#!/usr/bin/env bash
# skill: wmctrl
# danaco-id: danaco-id-0366
# program: wmctrl
# plik: scripts/lista-okien.sh
# Lista okien menedżera (_NET_CLIENT_LIST) z identyfikatorem, pulpitem, geometrią i tytułem — zamiennik
# wmctrl -l -G, który w wersji 1.07 pada (kod 139), gdy żadne okno nie ma WM_CLIENT_MACHINE (np. same okna Tk).
# Użycie: lista-okien.sh   (DISPLAY i XAUTHORITY z ekran.sh)
set -euo pipefail
lista=$(xprop -root _NET_CLIENT_LIST | sed -n 's/.*# //p' | tr -d ',')
for id in $lista; do
  pulpit=$(xprop -id "$id" _NET_WM_DESKTOP 2> /dev/null | sed -n 's/.* = //p')
  eval "$(xdotool getwindowgeometry --shell "$id")"
  printf '0x%08x %2s %5s %5s %5s %5s %s\n' "$id" "${pulpit:--}" "$X" "$Y" "$WIDTH" "$HEIGHT" "$(xdotool getwindowname "$id")"
done
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wmctrl` · danaco-id-0366 · plik `scripts/lista-okien.sh`
