#!/bin/bash
# skill: cspell
# danaco-id: danaco-id-0387
# program: cspell
# plik: scripts/zlicz-bledy.sh
# Użycie: bash zlicz-bledy.sh WZORZEC_LUB_PLIK...   (wzorce z gwiazdkami podawaj w cudzysłowie)
# Uruchamia cspell lint i wypisuje wiersz bledy=N unikalnych=U, gdzie N to liczba zgłoszeń Unknown word, a U liczba różnych
# słów. Pod spodem wypisuje listę różnych nieznanych słów (do dopisania do words albo poprawy). Kod wyjścia 0, gdy brak
# zgłoszeń, 1 gdy są zgłoszenia, 2 gdy cspell zakończył się błędem narzędzia.
set -u

[ "$#" -ge 1 ] || { echo "Użycie: zlicz-bledy.sh WZORZEC_LUB_PLIK..." >&2; exit 2; }

wynik="$(cspell lint --no-progress --no-summary "$@" 2>&1)"
kod=$?
if [ "$kod" -gt 1 ]; then
    echo "$wynik" >&2
    exit 2
fi

zgloszenia="$(printf '%s\n' "$wynik" | grep 'Unknown word' || true)"
if [ -z "$zgloszenia" ]; then
    echo "bledy=0 unikalnych=0"
    exit 0
fi

slowa="$(printf '%s\n' "$zgloszenia" | sed -E 's/.*Unknown word \(([^)]*)\).*/\1/' | sort -u)"
echo "bledy=$(printf '%s\n' "$zgloszenia" | grep -c .) unikalnych=$(printf '%s\n' "$slowa" | grep -c .)"
printf '%s\n' "$slowa"
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cspell` · danaco-id-0387 · plik `scripts/zlicz-bledy.sh`
