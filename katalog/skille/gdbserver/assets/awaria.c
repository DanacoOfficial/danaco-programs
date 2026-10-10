// skill: gdbserver
// danaco-id: danaco-id-0709
// program: gdbserver
// plik: assets/awaria.c
#include <stdio.h>
#include <stdlib.h>

static int suma(const int *t, int n) {
    int s = 0;
    for (int i = 0; i <= n; i++) s += t[i];
    return s;
}

static int poziom(int n, int *p) {
    if (n == 0) return *p;
    return poziom(n - 1, p) + 1;
}

int main(int argc, char **argv) {
    int glebokosc = argc > 1 ? atoi(argv[1]) : 3;
    int t[3] = {1, 2, 3};
    printf("suma=%d\n", suma(t, 3));
    fflush(stdout);
    int *wsk = NULL;
    printf("wynik=%d\n", poziom(glebokosc, wsk));
    return 0;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `gdbserver` · danaco-id-0709 · plik `assets/awaria.c`
