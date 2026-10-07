#!/bin/sh
# skill: argos-translate
# danaco-id: danaco-id-0374
# program: argos-translate
# plik: scripts/tlumacz-plik.sh
set -eu

uzycie() {
    echo "użycie: tlumacz-plik.sh OD DO PLIK_WEJSCIOWY [PLIK_WYJSCIOWY]" >&2
    echo "przykład: tlumacz-plik.sh pl en oferta.txt oferta-en.txt" >&2
    exit 2
}

if [ "$#" -lt 3 ] || [ "$#" -gt 4 ]; then
    uzycie
fi

jezyk_od=$1
jezyk_do=$2
wejscie=$3
wyjscie=${4:-}

if [ ! -f "$wejscie" ]; then
    echo "brak pliku wejściowego: $wejscie" >&2
    exit 2
fi

if [ -n "$wyjscie" ] && [ "$wyjscie" = "$wejscie" ]; then
    echo "plik wyjściowy nie może być plikiem wejściowym" >&2
    exit 2
fi

wynik=$(argos-translate --from-lang "$jezyk_od" --to-lang "$jezyk_do" < "$wejscie")

wiersze_zrodla=$(printf '%s\n' "$(cat "$wejscie")" | grep -c '')
wiersze_wyniku=$(printf '%s\n' "$wynik" | grep -c '')

if [ -n "$wyjscie" ]; then
    printf '%s\n' "$wynik" > "$wyjscie"
else
    printf '%s\n' "$wynik"
fi

echo "wiersze: $wiersze_zrodla -> $wiersze_wyniku" >&2
if [ "$wiersze_zrodla" -ne "$wiersze_wyniku" ]; then
    echo "liczba wierszy różni się od źródła: sprawdź początek i koniec pliku" >&2
    exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `argos-translate` · danaco-id-0374 · plik `scripts/tlumacz-plik.sh`
