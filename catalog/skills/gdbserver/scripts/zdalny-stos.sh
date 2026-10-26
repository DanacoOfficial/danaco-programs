#!/usr/bin/env bash
# skill: gdbserver
# danaco-id: danaco-id-0709
# program: gdbserver
# plik: scripts/zdalny-stos.sh
# Uruchamia program pod gdbserver na wolnym porcie pętli zwrotnej, łączy gdb w trybie wsadowym
# i wypisuje stos wywołań w chwili sygnału. Serwer jest zawsze zamykany na końcu.
# Użycie: zdalny-stos.sh PROGRAM [ARGUMENTY...]
# Kody wyjścia: 0 raport wypisany, 2 błąd użycia.
set -euo pipefail

if [ $# -lt 1 ] || [ ! -x "$1" ]; then
  echo "BŁĄD: podaj plik wykonywalny: zdalny-stos.sh PROGRAM [ARGUMENTY...]" >&2
  exit 2
fi
program=$1

port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
dziennik=$(mktemp)
trap 'kill "${serwer:-0}" 2>/dev/null || true; rm -f "$dziennik"' EXIT

timeout 60 gdbserver --once "127.0.0.1:$port" "$@" > "$dziennik" 2>&1 &
serwer=$!
for _ in 1 2 3 4 5 6 7 8 9 10; do
  grep -q 'Listening on port' "$dziennik" && break
  sleep 0.3
done

timeout 60 gdb -batch -ex 'set sysroot /' -ex "target remote 127.0.0.1:$port" -ex continue -ex 'bt 12' \
  "$program" < /dev/null 2>&1 | grep -v -e '^\[Thread' -e '^Using host'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gdbserver` · danaco-id-0709 · plik `scripts/zdalny-stos.sh`
