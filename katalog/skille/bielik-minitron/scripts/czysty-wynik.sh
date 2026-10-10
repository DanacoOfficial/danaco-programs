#!/bin/sh
# skill: bielik-minitron
# danaco-id: danaco-id-0032
# program: bielik-minitron
# plik: scripts/czysty-wynik.sh
#
# Czyści wynik bielik-minitron i bielik: usuwa znacznik "[end of text]" oraz puste wiersze brzegowe.
# Kod wyjścia 3 oznacza, że w wyniku nie było "[end of text]", czyli odpowiedź ucięto limitem BIELIK_TOKENY.
# Użycie: sh czysty-wynik.sh surowy.txt > czysty.txt || echo "UCIĘTE"
# Bez argumentu skrypt czyta standardowe wejście.
T=$(cat "${1:--}")
printf '%s\n' "$T" | sed 's/[[:space:]]*\[end of text\][[:space:]]*$//' | sed '/./,$!d' | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}'
case "$T" in *"[end of text]"*) exit 0 ;; *) exit 3 ;; esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bielik-minitron` · danaco-id-0032 · plik `scripts/czysty-wynik.sh`
