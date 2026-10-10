#!/usr/bin/env bash
# skill: llvm-cov
# danaco-id: danaco-id-1035
# program: llvm-cov
# plik: scripts/zbuduj-z-pokryciem.sh
# Buduje program C lub C++ clangiem z instrumentacją pokrycia source-based (-O0, czytelne wiersze).
# Użycie: zbuduj-z-pokryciem.sh zrodlo.c wynik [dodatkowe flagi kompilatora...]
# Kod wyjścia: 0 binarka powstała i ma mapowanie pokrycia, 1 błąd budowy, 2 błąd użycia.
set -euo pipefail

if [ "$#" -lt 2 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: użycie: zbuduj-z-pokryciem.sh zrodlo.c wynik [flagi...]" >&2
  exit 2
fi

zrodlo=$1
wynik=$2
shift 2

kompilator=clang
case "$zrodlo" in
  *.cc | *.cpp | *.cxx) kompilator=clang++ ;;
esac

if ! "$kompilator" -fprofile-instr-generate -fcoverage-mapping -O0 -g -o "$wynik" "$zrodlo" "$@"; then
  echo "BŁĄD: budowa nie powiodła się" >&2
  exit 1
fi

if ! llvm-readelf -S "$wynik" | grep '__llvm_covmap' > /dev/null; then
  echo "BŁĄD: binarka nie zawiera mapowania pokrycia" >&2
  exit 1
fi
echo "zbudowano $wynik z instrumentacją pokrycia"
echo "uruchom: LLVM_PROFILE_FILE=\"cov-%p.profraw\" ./$wynik …"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `llvm-cov` · danaco-id-1035 · plik `scripts/zbuduj-z-pokryciem.sh`
