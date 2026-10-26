/* skill: flamegraph · danaco-id-0704 · program: flamegraph · plik: assets/obciazenie.c */
/* Program próbny: dwie gorące funkcje po ok. 1 s; gcc -O1 -g -fno-inline -fno-omit-frame-pointer. */
#include <stdio.h>

static double suma_polowek(long n) {
    volatile double s = 0;
    for (long i = 0; i < n; i++) s += i * 0.5;
    return s;
}

static double szereg_harmoniczny(long n) {
    volatile double s = 1;
    for (long i = 1; i < n; i++) s += 1.0 / i;
    return s;
}

int main(void) {
    double s = 0;
    for (int k = 0; k < 10; k++) {
        s += suma_polowek(30000000);
        s += szereg_harmoniczny(30000000);
    }
    printf("%.0f\n", s);
    return 0;
}
/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. */
