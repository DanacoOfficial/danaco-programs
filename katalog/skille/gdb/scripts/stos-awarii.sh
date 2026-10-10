#!/usr/bin/env bash
# skill: gdb
# danaco-id: danaco-id-0708
# program: gdb
# plik: scripts/stos-awarii.sh
# Uruchamia program pod gdb w trybie wsadowym i wypisuje zwięzły raport awarii: sygnał, miejsce,
# stos wywołań, argumenty i zmienne lokalne ramki 0. Nic nie zmienia poza uruchomieniem programu.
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
timeout "$limit" gdb -batch -ex run -ex 'bt 12' -ex 'frame 0' -ex 'info args' -ex 'info locals' \
  --args "$@" < /dev/null > "$wynik" 2>&1 || true

sygnal=$(grep -m1 -o 'received signal [A-Z0-9]*' "$wynik" | awk '{print $3}' || true)
if [ -z "$sygnal" ]; then
  echo "sygnał: brak (program zakończył się sam albo przekroczył limit ${limit} s)"
  exit 0
fi
echo "sygnał: $sygnal"
grep -v -e '^\[Thread' -e '^Using host' -e '^\[Inferior' -e '^warning: ' "$wynik" | sed -n '/received signal/,$p'
exit 10

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gdb` · danaco-id-0708 · plik `scripts/stos-awarii.sh`
