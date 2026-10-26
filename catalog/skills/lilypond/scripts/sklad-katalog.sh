#!/bin/sh
# skill: lilypond
# danaco-id: danaco-id-0507
# program: lilypond
# plik: scripts/sklad-katalog.sh
set -eu

uzycie() {
    echo "użycie: sklad-katalog.sh KATALOG_ZRODEL KATALOG_WYNIKOW [LICZBA_ZADAN]" >&2
    echo "składa wszystkie pliki .ly z katalogu źródeł do PDF i MIDI w jednym wywołaniu lilypond" >&2
    exit 2
}

if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
    uzycie
fi

zrodla=$1
wyniki=$2
zadania=${3:-4}

if [ ! -d "$zrodla" ]; then
    echo "brak katalogu źródeł: $zrodla" >&2
    exit 2
fi

case "$zadania" in
    ''|*[!0-9]*) echo "liczba zadań musi być liczbą całkowitą: $zadania" >&2; exit 2 ;;
esac

liczba_ly=$(find "$zrodla" -maxdepth 1 -name '*.ly' | wc -l)
if [ "$liczba_ly" -eq 0 ]; then
    echo "brak plików .ly w katalogu: $zrodla" >&2
    exit 2
fi

mkdir -p "$wyniki"
dziennik="$wyniki/sklad.log"
kod_lilypond=0
lilypond --loglevel=WARNING -dno-point-and-click -djob-count="$zadania" -o "$wyniki" "$zrodla"/*.ly > "$dziennik" 2>&1 || kod_lilypond=$?

ostrzezenia=$(grep -c 'warning:' "$dziennik" || true)
liczba_pdf=$(find "$wyniki" -maxdepth 1 -name '*.pdf' | wc -l)

cat "$dziennik"
echo "pliki ly: $liczba_ly, pdf: $liczba_pdf, ostrzeżenia: $ostrzezenia, kod lilypond: $kod_lilypond"

if [ "$kod_lilypond" -ne 0 ]; then
    exit 1
fi
if [ "$liczba_pdf" -ne "$liczba_ly" ]; then
    exit 1
fi
if [ "$ostrzezenia" -ne 0 ]; then
    exit 3
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lilypond` · danaco-id-0507 · plik `scripts/sklad-katalog.sh`
