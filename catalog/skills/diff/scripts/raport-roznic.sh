#!/bin/bash
# skill: diff
# danaco-id: danaco-id-0689
# program: diff
# plik: scripts/raport-roznic.sh
# Użycie: bash raport-roznic.sh KATALOG1 KATALOG2
# Podsumowuje diff -rq dwóch katalogów jednym wierszem: tylko-w-pierwszym=N tylko-w-drugim=M rozne=K. Komunikaty diff
# są czytane w locale C, bo w pl_PL są tłumaczone. Kod wyjścia 0 oznacza, że raport powstał (także gdy są różnice).
set -u

katalog1="${1:?podaj pierwszy katalog}"
katalog2="${2:?podaj drugi katalog}"
katalog1="${katalog1%/}"
katalog2="${katalog2%/}"

LC_ALL=C diff -rq "$katalog1" "$katalog2" | awk -v a="$katalog1" '
    /^Only in / { if (index($0, "Only in " a) == 1) pierwszy++; else drugi++; next }
    /^Files .* differ$/ { rozne++ }
    END { printf "tylko-w-pierwszym=%d tylko-w-drugim=%d rozne=%d\n", pierwszy, drugi, rozne }'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `diff` · danaco-id-0689 · plik `scripts/raport-roznic.sh`
