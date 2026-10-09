#!/usr/bin/env bash
# Awaria programu natywnego (C/C++/Rust): stos z gdb (wsadowo), a potem – bo miejsce awarii często
# NIE jest miejscem błędu – ten sam przebieg pod valgrind (memcheck) i, jeśli podasz źródło,
# kompilacja z AddressSanitizer + UBSan i wskazanie pierwszego niepoprawnego dostępu.
# Użycie: awaria-natywna.sh [--zrodlo plik.c|.cpp] -- ./program args…
set -uo pipefail
ZR=""; [ "${1:-}" = "--zrodlo" ] && { ZR=$2; shift 2; }
[ "${1:-}" = "--" ] && shift
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/konta/$USER/tmp}/awaria.XXXX")
echo "== 1. gdb: gdzie program padł"
gdb -q -batch -ex 'set pagination off' -ex run -ex 'bt 15' -ex 'info frame' --args "$@" 2>&1 \
  | /usr/bin/grep -E '^(Program received|#[0-9]+|.*SIG[A-Z]+|\[Inferior .* exited)' | head -20
echo "== 2. valgrind memcheck: pierwszy błędny dostęp do pamięci"
valgrind -q --error-exitcode=99 --track-origins=yes --log-file="$T/vg.txt" "$@" >/dev/null 2>&1
/usr/bin/grep -m1 -A8 -E 'Invalid (read|write)|uninitialised|Invalid free|Mismatched' "$T/vg.txt" | sed 's/^==[0-9]*== //' || echo "(valgrind nic nie zgłosił)"
if [ -n "$ZR" ]; then
  echo "== 3. AddressSanitizer + UBSan (rekompilacja $ZR)"
  case "$ZR" in *.cpp|*.cc) CC=clang++;; *) CC=clang;; esac
  $CC -g -O1 -fno-omit-frame-pointer -fsanitize=address,undefined "$ZR" -o "$T/asan" 2>&1 | tail -3
  # bez symbolizera ASan pokazuje same adresy (sprawdzone) – wskazujemy go jawnie
  ASAN_SYMBOLIZER_PATH=$(command -v llvm-symbolizer) ASAN_OPTIONS=detect_leaks=1:abort_on_error=0:symbolize=1 "$T/asan" "${@:2}" 2>&1 >/dev/null \
    | /usr/bin/grep -E 'ERROR: AddressSanitizer|runtime error|^    #[0-4] |is located|SUMMARY' | head -14
fi
rm -r "$T" >/dev/null 2>&1
