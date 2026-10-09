#!/usr/bin/env bash
# skill: ping
# danaco-id: danaco-id-1210
# program: ping
# plik: scripts/mtu-sciezki.sh
# Wyznacza MTU ścieżki IPv4 do hosta przez wyszukiwanie binarne rozmiaru ping -M do (zakaz fragmentacji).
# Użycie: mtu-sciezki.sh HOST [MAKS_MTU] ; kod 0 i wynik, 1 gdy host nie odpowiada nawet na mały pakiet
set -uo pipefail

host="${1:?podaj host, np. 10.77.0.1}"
maks_mtu="${2:-9000}"
naglowki=28

przechodzi() {
  ping -n -c 1 -W 1 -M do -s "$1" "$host" > /dev/null 2>&1
}

if ! przechodzi 0; then
  echo "host $host nie odpowiada na ping (sprawdź ping -c 3 $host)" >&2
  exit 1
fi

dol=0
gora=$((maks_mtu - naglowki))
if przechodzi "$gora"; then
  dol=$gora
fi
while [ $((gora - dol)) -gt 1 ]; do
  srodek=$(((dol + gora) / 2))
  if przechodzi "$srodek"; then
    dol=$srodek
  else
    gora=$srodek
  fi
done

echo "MTU ścieżki do $host: $((dol + naglowki)) (największy ładunek ping -s $dol)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ping` · danaco-id-1210 · plik `scripts/mtu-sciezki.sh`
