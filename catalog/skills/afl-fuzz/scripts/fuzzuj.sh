#!/usr/bin/env bash
# skill: afl-fuzz
# danaco-id: danaco-id-1000
# program: afl-fuzz
# plik: scripts/fuzzuj.sh
# Buduje cel afl-cc, uruchamia afl-fuzz z ustawieniami dla tego serwera i drukuje podsumowanie.
# Użycie: fuzzuj.sh cel.c katalog_ziaren sekundy [plik]
#   czwarty argument "plik" podaje wejście przez @@ zamiast stdin. Zmienne: ASAN=1 (AFL_USE_ASAN), SLOWNIK=plik.dict.
# Wyniki: katalog fuzz-wyniki obok pliku źródłowego. Kod wyjścia: 0 brak znalezisk, 1 są awarie lub zawieszenia, 2 błąd użycia.
set -uo pipefail

if [ "$#" -lt 3 ] || [ ! -f "$1" ] || [ ! -d "$2" ]; then
  echo "BŁĄD: użycie: fuzzuj.sh cel.c katalog_ziaren sekundy [plik]" >&2
  exit 2
fi

zrodlo=$1
ziarna=$2
sekundy=$3
tryb=${4:-stdin}
wyniki="$(dirname "$zrodlo")/fuzz-wyniki"
cel="$wyniki/cel"

/danaco-nexus/danaco-programs/bin/rm -rf "$wyniki"
mkdir -p "$wyniki"

if [ "${ASAN:-0}" = "1" ]; then
  export AFL_USE_ASAN=1
fi
if ! afl-cc -g -O1 -o "$cel" "$zrodlo" > "$wyniki/budowa.log" 2>&1; then
  head -5 "$wyniki/budowa.log" >&2
  echo "BŁĄD: budowa celu nie powiodła się" >&2
  exit 2
fi

export AFL_NO_UI=1 AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1 AFL_SKIP_CPUFREQ=1
if [ "${ASAN:-0}" = "1" ]; then
  export ASAN_OPTIONS=abort_on_error=1:symbolize=0:detect_leaks=0
  pamiec=(-m none)
else
  pamiec=()
fi
slownik=()
if [ -n "${SLOWNIK:-}" ]; then
  slownik=(-x "$SLOWNIK")
fi

cel_wywolanie=("$cel")
if [ "$tryb" = "plik" ]; then
  cel_wywolanie+=(@@)
fi

nice -n 10 timeout $((sekundy + 60)) afl-fuzz -i "$ziarna" -o "$wyniki/afl" -t 2000 -V "$sekundy" \
  "${pamiec[@]}" "${slownik[@]}" -- "${cel_wywolanie[@]}" > "$wyniki/afl.log" 2>&1
kod=$?
if [ ! -f "$wyniki/afl/default/fuzzer_stats" ]; then
  tail -5 "$wyniki/afl.log" | sed 's/\x1b\[[0-9;]*m//g' >&2
  echo "BŁĄD: afl-fuzz nie wystartował (kod $kod)" >&2
  exit 2
fi

statystyki="$wyniki/afl/default/fuzzer_stats"
pole() { awk -F' *: *' -v klucz="$1" '$1 == klucz { print $2 }' "$statystyki"; }
awarie=$(find "$wyniki/afl/default/crashes" -name 'id:*' | wc -l)
zawieszenia=$(find "$wyniki/afl/default/hangs" -name 'id:*' | wc -l)

echo "wykonania: $(pole execs_done), na sekundę: $(pole execs_per_sec)"
echo "pokrycie mapy: $(pole bitmap_cvg), przypadki w kolejce: $(pole corpus_count)"
echo "awarie (crashes): $awarie"
echo "zawieszenia (hangs): $zawieszenia"
if [ "$awarie" -gt 0 ]; then
  find "$wyniki/afl/default/crashes" -name 'id:*' | head -3 | sed 's/^/  /'
fi
[ $((awarie + zawieszenia)) -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `afl-fuzz` · danaco-id-1000 · plik `scripts/fuzzuj.sh`
