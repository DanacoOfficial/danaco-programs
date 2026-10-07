#!/bin/sh
# Czyści wynik bielik-minitron / bielik: usuwa znacznik "[end of text]" i puste wiersze brzegowe.
# Kod wyjścia 3 = w wyniku NIE było "[end of text]" -> odpowiedź ucięta limitem BIELIK_TOKENY.
#   bielik-minitron "..." > surowy.txt; sh czysty-wynik.sh surowy.txt > czysty.txt || echo "UCIĘTE"
# Bez argumentu czyta stdin.
T=$(cat "${1:--}")
printf '%s\n' "$T" | sed 's/[[:space:]]*\[end of text\][[:space:]]*$//' | sed '/./,$!d' | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}'
case "$T" in *"[end of text]"*) exit 0 ;; *) exit 3 ;; esac
