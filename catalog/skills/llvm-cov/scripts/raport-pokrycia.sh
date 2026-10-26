#!/usr/bin/env bash
# skill: llvm-cov
# danaco-id: danaco-id-1035
# program: llvm-cov
# plik: scripts/raport-pokrycia.sh
# Scala pliki .profraw, drukuje raport pokrycia i sprawdza próg liniowy; opcjonalnie zapisuje HTML i lcov.
# Użycie: raport-pokrycia.sh binarka [--katalog DIR] [--min-linie PROCENT] [--html DIR] [--lcov PLIK] [--pomin REGEX]
# Kod wyjścia: 0 raport gotowy i próg spełniony, 1 pokrycie poniżej progu lub brak danych, 2 błąd użycia.
set -euo pipefail

if [ "$#" -lt 1 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: podaj binarkę zbudowaną z instrumentacją pokrycia" >&2
  exit 2
fi

binarka=$1
shift
katalog=.
prog=""
html=""
lcov=""
pomin='/usr/|/danaco-nexus/danaco-programs/'

while [ "$#" -gt 0 ]; do
  case "$1" in
    --katalog) katalog=$2; shift 2 ;;
    --min-linie) prog=$2; shift 2 ;;
    --html) html=$2; shift 2 ;;
    --lcov) lcov=$2; shift 2 ;;
    --pomin) pomin=$2; shift 2 ;;
    *) echo "BŁĄD: nieznana opcja $1" >&2; exit 2 ;;
  esac
done

pliki=$(find "$katalog" -maxdepth 1 -name '*.profraw' | sort)
if [ -z "$pliki" ]; then
  echo "BŁĄD: brak plików .profraw w $katalog (uruchom program z LLVM_PROFILE_FILE=\"cov-%p.profraw\")" >&2
  exit 1
fi

profil=$(mktemp "${TMPDIR:-/tmp}/pokrycie.XXXXXX.profdata")
trap '/danaco-nexus/danaco-programs/bin/rm -f "$profil"' EXIT
# shellcheck disable=SC2086
llvm-profdata merge -sparse -o "$profil" $pliki

llvm-cov report "$binarka" -instr-profile="$profil" -ignore-filename-regex="$pomin"

if [ -n "$html" ]; then
  llvm-cov show "$binarka" -instr-profile="$profil" -format=html -output-dir="$html" -ignore-filename-regex="$pomin" > /dev/null
  echo "raport HTML: $html/index.html"
fi
if [ -n "$lcov" ]; then
  llvm-cov export "$binarka" -instr-profile="$profil" -format=lcov -ignore-filename-regex="$pomin" > "$lcov"
  echo "lcov: $lcov"
fi

if [ -n "$prog" ]; then
  linie=$(llvm-cov export -summary-only "$binarka" -instr-profile="$profil" -ignore-filename-regex="$pomin" \
    | jq -r '.data[0].totals.lines.percent')
  if awk -v l="$linie" -v p="$prog" 'BEGIN { exit !(l + 0 < p + 0) }'; then
    printf 'pokrycie linii %.2f%% poniżej progu %s%%\n' "$linie" "$prog" >&2
    exit 1
  fi
  printf 'pokrycie linii %.2f%% spełnia próg %s%%\n' "$linie" "$prog"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `llvm-cov` · danaco-id-1035 · plik `scripts/raport-pokrycia.sh`
