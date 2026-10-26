#!/usr/bin/env bash
# skill: ufw
# danaco-id: danaco-id-1207
# program: ufw
# plik: scripts/podsumuj-blokady.sh
# Podsumowanie wpisów ufw z dziennika (/var/log/ufw.log albo journalctl -k): rodzaje, adresy, porty docelowe.
# Użycie: sudo cat /var/log/ufw.log | podsumuj-blokady.sh [--ile N] [PLIK]
set -euo pipefail

ile=10
if [ "${1:-}" = "--ile" ]; then
  ile="${2:?podaj liczbę pozycji}"
  shift 2
fi
plik="${1:--}"

awk -v ile="$ile" '
function pole(nazwa) {
  if (match($0, " " nazwa "=[^ ]*")) return substr($0, RSTART + length(nazwa) + 2, RLENGTH - length(nazwa) - 2)
  return ""
}
/\[UFW / {
  match($0, /\[UFW [A-Z ]+\]/)
  rodzaj = substr($0, RSTART + 5, RLENGTH - 6)
  razem++
  rodzaje[rodzaj]++
  if (rodzaj !~ /BLOCK/) next
  blokady++
  zrodla[pole("SRC")]++
  proto = pole("PROTO")
  dpt = pole("DPT")
  porty[(dpt == "" ? "-" : dpt) "/" tolower(proto)]++
  interfejsy[pole("IN")]++
}
function najwieksze(tablica, tytul,    k, polecenie) {
  print "-- " tytul ":"
  fflush()
  polecenie = "sort -t \"\t\" -k1,1nr -k2,2 | head -n " ile
  for (k in tablica) printf "%7d\t%s\n", tablica[k], k | polecenie
  close(polecenie)
}
END {
  printf "wpisów ufw: %d, w tym blokad: %d\n", razem, blokady
  if (!razem) exit 0
  najwieksze(rodzaje, "rodzaje wpisów")
  if (!blokady) exit 0
  najwieksze(zrodla, "adresy źródłowe blokad")
  najwieksze(porty, "porty docelowe blokad")
  najwieksze(interfejsy, "interfejsy wejściowe")
}
' "$plik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ufw` · danaco-id-1207 · plik `scripts/podsumuj-blokady.sh`
