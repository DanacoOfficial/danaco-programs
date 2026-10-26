/* skill: valgrind · danaco-id-0907 · program: valgrind · plik: assets/bledy.c */
/* Program próbny z celowymi błędami: ./bledy wyciek|zapis|niezainicjowane|wyscig|sterta|cpu; gcc -g -O0 -pthread. */
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int licznik;

static void *praca(void *arg) {
    (void)arg;
    for (int i = 0; i < 1000; i++)
        licznik++;
    return NULL;
}

static double suma_polowek(long n) {
    double s = 0;
    for (long i = 0; i < n; i++)
        s += i * 0.5;
    return s;
}

static double szereg(long n) {
    double s = 1;
    for (long i = 1; i < n; i++)
        s += 1.0 / i;
    return s;
}

int main(int argc, char **argv) {
    const char *tryb = argc > 1 ? argv[1] : "wyciek";
    if (!strcmp(tryb, "wyciek")) {
        char *p = malloc(40);
        strcpy(p, "nigdy nie zwolnione");
        printf("%s\n", p);
    } else if (!strcmp(tryb, "zapis")) {
        int *t = malloc(10 * sizeof(int));
        t[10] = 1;
        free(t);
    } else if (!strcmp(tryb, "niezainicjowane")) {
        int x;
        if (argc > 5)
            x = 1;
        if (x == 1)
            puts("jeden");
    } else if (!strcmp(tryb, "wyscig")) {
        pthread_t a, b;
        pthread_create(&a, NULL, praca, NULL);
        pthread_create(&b, NULL, praca, NULL);
        pthread_join(a, NULL);
        pthread_join(b, NULL);
        printf("%d\n", licznik);
    } else if (!strcmp(tryb, "sterta")) {
        char *bloki[50];
        for (int i = 0; i < 50; i++)
            bloki[i] = calloc(1, 100000);
        for (int i = 0; i < 50; i++)
            free(bloki[i]);
    } else {
        printf("%.0f\n", suma_polowek(3000000) + szereg(1000000));
    }
    return 0;
}
/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. */
