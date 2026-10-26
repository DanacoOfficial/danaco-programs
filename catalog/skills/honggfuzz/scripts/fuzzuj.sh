#!/usr/bin/env bash
# skill: honggfuzz
# danaco-id: danaco-id-1022
# program: honggfuzz
# plik: scripts/fuzzuj.sh
# Sesja honggfuzz z limitami odpowiednimi dla serwera współdzielonego i ze stałym układem katalogów.
# Użycie: fuzzuj.sh CEL KORPUS_WE KATALOG_WYNIKOW [SEKUNDY=60] [WATKI=2] [-- dodatkowe opcje honggfuzz]
# KORPUS_WE zostaje nietknięty: nowe wejścia trafiają do KATALOG_WYNIKOW/korpus, awarie do KATALOG_WYNIKOW/awarie.
# Kod wyjścia: 0 brak awarii, 3 znaleziono awarię (--exit_code_upon_crash), inne: błąd narzędzia lub limitu czasu.
set -uo pipefail

if [ "$#" -lt 3 ]; then
  echo "użycie: $0 CEL KORPUS_WE KATALOG_WYNIKOW [SEKUNDY] [WATKI] [-- opcje honggfuzz]" >&2
  exit 64
fi
cel=$1; we=$2; wyn=$3; sek=${4:-60}; watki=${5:-2}
if [ "$#" -gt 5 ]; then shift 5; else set --; fi
[ "${1:-}" = "--" ] && shift
[ -x "$cel" ] || { echo "cel $cel nie jest plikiem wykonywalnym" >&2; exit 64; }
[ -d "$we" ] || { echo "brak katalogu korpusu $we" >&2; exit 64; }
if [ "$watki" -gt 4 ]; then
  echo "liczba wątków ograniczona do 4 (serwer współdzielony)" >&2
  watki=4
fi
mkdir -p "$wyn/korpus" "$wyn/awarie"

OMP_NUM_THREADS=4 nice -n 10 timeout $((sek + 60)) honggfuzz \
  -i "$we" -o "$wyn/korpus" -W "$wyn" --crashdir "$wyn/awarie" \
  --run_time "$sek" --threads "$watki" --exit_upon_crash --exit_code_upon_crash 3 -v "$@" \
  -- "$cel" >"$wyn/sesja.log" 2>&1
kod=$?
grep -E "^Summary" "$wyn/sesja.log" | tail -1
n=$(find "$wyn/awarie" -maxdepth 1 -name '*.fuzz' | wc -l)
echo "awarie zapisane: $n (katalog $wyn/awarie, raport $wyn/HONGGFUZZ.REPORT.TXT)"
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `honggfuzz` · danaco-id-1022 · plik `scripts/fuzzuj.sh`
