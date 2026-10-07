#!/usr/bin/env bash
# skill: unexpand
# danaco-id: danaco-id-0229
# program: unexpand
# plik: scripts/pokaz-zachowanie.sh
# Pokazuje, kiedy unexpand zamienia spacje na tabulatory. Tabulator w wyniku zapisuje jako ^I (cat -A).
# Każdy wiersz ma postać "opis: wynik".
echo "8 spacji, domyślnie: $(printf '        a\n' | unexpand | cat -A)"
echo "4 spacje, domyślnie: $(printf '    a\n' | unexpand | grep -c '^ ') wiersz ze spacjami"
echo "4 spacje, -t 4: $(printf '    a\n' | unexpand -t 4 | cat -A)"
echo "16 spacji, domyślnie: $(printf '                a\n' | unexpand | cat -A)"
echo "pierwsze wcięcie, -t 4 --first-only: $(printf '    a    b\n' | unexpand --first-only -t 4 | cat -A)"
echo "7 spacji w środku, -a: $(printf 'a       b\n' | unexpand -a | cat -A)"
echo "2 spacje w środku, -a: $(printf '    a  b\n' | unexpand -a | grep -c "$(printf '\t')" || true) wierszy z tabulatorem"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `unexpand` · danaco-id-0229 · plik `scripts/pokaz-zachowanie.sh`
