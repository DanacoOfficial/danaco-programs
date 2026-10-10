#!/bin/bash
# skill: rr
# danaco-id: danaco-id-0852
# program: rr
# plik: scripts/sprawdz-warunki.sh
# Sprawdza, czy rr może nagrywać na tym koncie, i podaje drogę, która zadziała.
set -u
RR_BIN=/danaco-nexus/danaco-programs/bin/rr
wersja=$("$RR_BIN" --version 2>&1 | head -1)
paranoid=$(cat /proc/sys/kernel/perf_event_paranoid)
echo "wersja: $wersja"
echo "perf_event_paranoid: $paranoid (rr wymaga <= 3)"
if [ "$paranoid" -le 3 ]; then
  echo "nagrywanie zwykłym kontem: dostępne"
else
  echo "nagrywanie zwykłym kontem: niedostępne — użyj sudo z pełną ścieżką: sudo $RR_BIN record …"
fi
if sudo -n true 2>/dev/null; then
  echo "sudo bez hasła: tak"
else
  echo "sudo bez hasła: nie — nagrywanie niemożliwe, zostaje gdb z watch -l"
fi
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rr` · danaco-id-0852 · plik `scripts/sprawdz-warunki.sh`
