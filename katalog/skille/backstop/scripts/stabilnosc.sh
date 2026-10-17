#!/usr/bin/env bash
# skill: backstop
# danaco-id: danaco-id-1004
# program: backstop
# plik: scripts/stabilnosc.sh
# Sprawdza, czy konfiguracja jest stabilna: jeden raz wzorce, potem N testów bez zmian w kodzie.
# Każdy test musi być zielony; inaczej wypisuje scenariusze, które drgają.
# Użycie: stabilnosc.sh backstop.json [N=3]
# Kody: 0 stabilna, 1 co najmniej jeden test czerwony, 3 błąd uruchomienia.
set -uo pipefail
CFG="${1:?podaj backstop.json}"; N="${2:-3}"
SKRYPTY="$(cd "$(dirname "$0")" && pwd)"
env -u DISPLAY nice -n 10 backstop reference --config="$CFG" > /dev/null 2>&1 || { echo "reference nie powiódł się"; exit 3; }
CZERWONE=0
for i in $(seq 1 "$N"); do
  WYNIK="$(bash "$SKRYPTY/kontrola-backstop.sh" "$CFG")"; KOD=$?
  echo "przebieg $i: $(echo "$WYNIK" | head -1)"
  [ "$KOD" = 0 ] || { CZERWONE=$((CZERWONE+1)); echo "$WYNIK" | tail -n +2; }
done
[ "$CZERWONE" = 0 ] && echo "STABILNA: $N z $N przebiegów zielonych" || echo "NIESTABILNA: $CZERWONE z $N przebiegów czerwonych"
[ "$CZERWONE" = 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `backstop` · danaco-id-1004 · plik `scripts/stabilnosc.sh`
