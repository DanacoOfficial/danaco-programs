#!/usr/bin/env bash
# skill: reg-cli
# danaco-id: danaco-id-1052
# program: reg-cli
# plik: scripts/porownaj-zrzuty.sh
# Porównanie katalogów zrzutów reg-cli ze stałą konwencją nazw i podsumowaniem z reg.json.
# Użycie: porownaj-zrzuty.sh AKTUALNE OCZEKIWANE WYNIKI [dodatkowe opcje reg-cli, np. -T 0.01]
# WYNIKI dostaje: diff/, reg.json, junit.xml, raport.html. Kod wyjścia reg-cli jest zachowany (1 = zmiana).
# Opcji -U (aktualizacja wzorca) skrypt nie przepuszcza: zatwierdzanie wykonaj świadomie ręcznie.
set -uo pipefail

if [ "$#" -lt 3 ]; then
  echo "użycie: $0 AKTUALNE OCZEKIWANE WYNIKI [opcje reg-cli]" >&2
  exit 2
fi
akt=$1; ocz=$2; wyn=$3; shift 3
for o in "$@"; do
  case "$o" in -U|--update) echo "opcja $o jest zablokowana w tym skrypcie" >&2; exit 2 ;; esac
done
[ -d "$akt" ] && [ -d "$ocz" ] || { echo "brak katalogu zrzutów: $akt albo $ocz" >&2; exit 2; }
mkdir -p "$wyn"

OMP_NUM_THREADS=4 nice -n 10 timeout 600 reg-cli "$akt" "$ocz" "$wyn/diff" \
  -J "$wyn/reg.json" -R "$wyn/raport.html" --junit "$wyn/junit.xml" -C 4 "$@" >"$wyn/reg.log" 2>&1
kod=$?
if [ -s "$wyn/reg.json" ]; then
  jq -r '"zmienione: \(.failedItems|length), nowe: \(.newItems|length), usunięte: \(.deletedItems|length), bez zmian: \(.passedItems|length)"' "$wyn/reg.json"
  jq -r '.failedItems[]? | "  zmieniony: \(.)"' "$wyn/reg.json"
else
  echo "reg-cli nie zapisał reg.json, log: $wyn/reg.log" >&2
fi
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `reg-cli` · danaco-id-1052 · plik `scripts/porownaj-zrzuty.sh`
