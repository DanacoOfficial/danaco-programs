// skill: perf
// danaco-id: danaco-id-0812
// program: perf
// plik: assets/obciazenia/macierz.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define N 4096
#define POWTORZENIA 6

static long suma_kolumnami(const int *m)
{
    long suma = 0;
    for (int kolumna = 0; kolumna < N; kolumna++)
        for (int wiersz = 0; wiersz < N; wiersz++)
            suma += m[(size_t)wiersz * N + kolumna];
    return suma;
}

static long suma_wierszami(const int *m)
{
    long suma = 0;
    for (int wiersz = 0; wiersz < N; wiersz++)
        for (int kolumna = 0; kolumna < N; kolumna++)
            suma += m[(size_t)wiersz * N + kolumna];
    return suma;
}

int main(int argc, char **argv)
{
    int wolny = argc > 1 && strcmp(argv[1], "szybki") != 0;
    int *m = malloc((size_t)N * N * sizeof(int));
    if (!m)
        return 1;
    for (size_t i = 0; i < (size_t)N * N; i++)
        m[i] = (int)(i % 7);
    long wynik = 0;
    for (int p = 0; p < POWTORZENIA; p++)
        wynik += wolny ? suma_kolumnami(m) : suma_wierszami(m);
    printf("%s suma=%ld\n", wolny ? "wolny" : "szybki", wynik);
    free(m);
    return 0;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `perf` · danaco-id-0812 · plik `assets/obciazenia/macierz.c`
