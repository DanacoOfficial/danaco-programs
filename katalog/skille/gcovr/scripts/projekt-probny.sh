#!/bin/sh
# skill: gcovr
# danaco-id: danaco-id-1014
# program: gcovr
# plik: scripts/projekt-probny.sh
# Zakłada w KATALOG projekt C do prób pokrycia: src/kwoty.c (brutto() z warunkiem stawka < 0,
# nieuzywana() bez wywołania), tests/test_kwoty.c (test sprawdza stawkę 23 i 0), kompiluje
# z --coverage -O0 -g do KATALOG/test_kwoty i uruchamia test raz (powstają pliki .gcno i .gcda).
# Użycie: projekt-probny.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K/src" "$K/tests"
cat > "$K/src/kwoty.c" <<'C'
long brutto(long netto, int stawka) {
    if (stawka < 0) return -1;
    if (stawka == 0) {
        return netto;
    }
    return netto + netto * stawka / 100;
}

int nieuzywana(void) {
    return 42;
}
C
cat > "$K/tests/test_kwoty.c" <<'C'
#include <stdio.h>
long brutto(long netto, int stawka);
int main(void) {
    int bledy = 0;
    if (brutto(10000, 23) != 12300) bledy++;
    if (brutto(10000, 0) != 10000) bledy++;
    printf("bledy=%d\n", bledy);
    return bledy;
}
C
cd "$K"
gcc --coverage -O0 -g src/kwoty.c tests/test_kwoty.c -o test_kwoty
./test_kwoty

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gcovr` · danaco-id-1014 · plik `scripts/projekt-probny.sh`
