#!/usr/bin/env bash
# skill: unexpand
# danaco-id: danaco-id-0229
# program: unexpand
# plik: scripts/spacje-na-tabulatory.sh
# Zamienia wcięcia spacjami na tabulatory i podaje liczbę wierszy z wcięciem spacjami przed i po.
# Użycie: spacje-na-tabulatory.sh PLIK_WEJSCIOWY PLIK_WYJSCIOWY [KROK]; domyślny krok 4
wejscie="${1:?podaj plik wejściowy}"
wyjscie="${2:?podaj plik wyjściowy}"
krok="${3:-4}"
[ -r "$wejscie" ] || { echo "BŁĄD: nie można odczytać pliku $wejscie" >&2; exit 1; }
[ "$wejscie" != "$wyjscie" ] || { echo "BŁĄD: plik wyjściowy musi być inny niż wejściowy" >&2; exit 1; }
unexpand --first-only -t "$krok" "$wejscie" > "$wyjscie"
przed="$(grep -c '^ ' "$wejscie" || true)"
po="$(grep -c '^ ' "$wyjscie" || true)"
tabulatory="$(grep -c "^$(printf '\t')" "$wyjscie" || true)"
echo "wiersze z wcięciem spacjami: ${przed} -> ${po}"
echo "wiersze z wcięciem tabulatorem w wyniku: ${tabulatory}"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `unexpand` · danaco-id-0229 · plik `scripts/spacje-na-tabulatory.sh`
