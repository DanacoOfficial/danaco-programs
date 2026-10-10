#!/usr/bin/env bash
# skill: rcodesign
# danaco-id: danaco-id-0944
# program: rcodesign
# plik: scripts/probny-macho.sh
# Buduje minimalny plik wykonywalny Mach-O dla macOS (clang i ld64.lld), do prób podpisu bez komputera Apple.
# Użycie: probny-macho.sh wynik [arm64|x86_64]   (domyślnie arm64)
# Kod wyjścia: 0 plik powstał, 1 błąd budowy, 2 błąd użycia.
set -euo pipefail

if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]; then
  echo "BŁĄD: użycie: probny-macho.sh wynik [arm64|x86_64]" >&2
  exit 2
fi

wynik=$(realpath -m "$1")
architektura=${2:-arm64}
case "$architektura" in
  arm64 | x86_64) ;;
  *) echo "BŁĄD: architektura to arm64 albo x86_64" >&2; exit 2 ;;
esac

katalog=$(mktemp -d "${TMPDIR:-/tmp}/probny-macho.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -rf "$katalog"' EXIT

printf 'int main(void) { return 0; }\n' > "$katalog/m.c"
clang --target="$architektura-apple-macos11" -c "$katalog/m.c" -o "$katalog/m.o"
ld64.lld -arch "$architektura" -platform_version macos 11.0 11.0 -e _main -o "$wynik" "$katalog/m.o" -undefined dynamic_lookup

if ! file "$wynik" | grep 'Mach-O' > /dev/null; then
  echo "BŁĄD: wynik nie jest plikiem Mach-O" >&2
  exit 1
fi
echo "zapisano $wynik ($architektura)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rcodesign` · danaco-id-0944 · plik `scripts/probny-macho.sh`
