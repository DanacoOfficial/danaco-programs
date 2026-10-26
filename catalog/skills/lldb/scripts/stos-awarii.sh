#!/usr/bin/env bash
# skill: lldb
# danaco-id: danaco-id-0775
# program: lldb
# plik: scripts/stos-awarii.sh
# Uruchamia program pod lldb w trybie wsadowym i wypisuje raport awarii: powód zatrzymania, stos
# wywołań i zmienne ramki 0. Nic nie zmienia poza uruchomieniem programu.
# Użycie: stos-awarii.sh [-t SEKUNDY] PROGRAM [ARGUMENTY...]
# Kody wyjścia: 0 program zakończył się bez sygnału, 10 złapano sygnał (raport na stdout), 2 błąd użycia.
set -euo pipefail

limit=60
if [ "${1:-}" = "-t" ]; then
  limit="${2:?brak liczby sekund po -t}"
  shift 2
fi
if [ $# -lt 1 ] || [ ! -x "$1" ]; then
  echo "BŁĄD: podaj plik wykonywalny: stos-awarii.sh [-t SEKUNDY] PROGRAM [ARGUMENTY...]" >&2
  exit 2
fi

wynik=$(mktemp)
trap 'rm -f "$wynik"' EXIT
# Polecenia po awarii wykonują się tylko z opcją -k; zwykłe -o są pomijane po sygnale.
timeout "$limit" lldb -b -o run -k 'bt 12' -k 'frame variable' -k quit \
  -- "$@" < /dev/null > "$wynik" 2>&1 || true

powod=$(grep -m1 -o 'stop reason = signal [A-Z0-9]*' "$wynik" | awk '{print $5}' || true)
if [ -z "$powod" ]; then
  echo "sygnał: brak (program zakończył się sam albo przekroczył limit ${limit} s)"
  exit 0
fi
echo "sygnał: $powod"
sed -n '/stop reason = signal/,$p' "$wynik"
exit 10

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lldb` · danaco-id-0775 · plik `scripts/stos-awarii.sh`
