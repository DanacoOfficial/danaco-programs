#!/usr/bin/env bash
# skill: ghidra-headless
# danaco-id: danaco-id-0061
# program: ghidra-headless
# plik: scripts/analizuj.sh
# Import, pełna analiza i eksport dekompilacji wszystkich funkcji jednego pliku binarnego.
# Kod wyjścia ghidra-headless nie wystarcza (błąd importu daje 0), dlatego skrypt czyta też dziennik.
# Użycie: analizuj.sh PLIK_BINARNY KATALOG_ROBOCZY [PLIK_WYNIKU] ; kody: 0 sukces, 1 błąd analizy, 2 zły argument
set -uo pipefail
plik="${1:?podaj plik binarny}"
kat="${2:?podaj katalog roboczy}"
wynik="${3:-dekompilacja.txt}"
skrypty="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$plik" ] || { echo "brak pliku: $plik" >&2; exit 2; }
mkdir -p "$kat/projekt"
kat="$(readlink -f "$kat")"
case "$wynik" in /*) ;; *) wynik="$kat/$wynik" ;; esac
dziennik="$kat/ghidra-$$.log"
ghidra-headless "$kat/projekt" "analiza-$$" -import "$(readlink -f "$plik")" -max-cpu 4 \
  -scriptPath "$skrypty" -postScript EksportDekompilacji.java "$wynik" -deleteProject > "$dziennik" 2>&1
kod=$?
if [ "$kod" -ne 0 ] || grep -q "ERROR REPORT\|Abort due to Headless" "$dziennik"; then
  echo "analiza nieudana (kod $kod), dziennik: $dziennik" >&2
  grep -E "ERROR|Abort due to Headless" "$dziennik" | tail -10 >&2
  exit 1
fi
echo "OK: dekompilacja $(grep -c '^// ===' "$wynik") funkcji w $wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ghidra-headless` · danaco-id-0061 · plik `scripts/analizuj.sh`
