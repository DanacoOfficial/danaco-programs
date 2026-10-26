// skill: llvm-cov
// danaco-id: danaco-id-1035
// program: llvm-cov
// plik: assets/kalk.c
/* Program pokazowy do prób pokrycia: trzy funkcje, część gałęzi wykonywana tylko dla wybranych danych. */
#include <stdio.h>
#include <stdlib.h>

int dziel(int a, int b) {
    if (b == 0) {
        return 0;
    }
    return a / b;
}

int znak(int x) {
    if (x > 0) return 1;
    if (x < 0) return -1;
    return 0;
}

int main(int argc, char **argv) {
    int a = argc > 1 ? atoi(argv[1]) : 10;
    int b = argc > 2 ? atoi(argv[2]) : 2;
    printf("%d %d\n", dziel(a, b), znak(a));
    return 0;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `llvm-cov` · danaco-id-1035 · plik `assets/kalk.c`
