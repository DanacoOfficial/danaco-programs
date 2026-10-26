/* skill: heaptrack · danaco-id-0729 · program: heaptrack · plik: assets/wyciek.c */
/* Program próbny: co trzeci bufor z bufor() nie jest zwalniany; z dowolnym argumentem zwalnia wszystko. */
#include <stdlib.h>
#include <string.h>

static char *bufor(int i) {
    char *p = malloc(1024);
    memset(p, i, 1024);
    return p;
}

int main(int argc, char **argv) {
    int napraw = argc > 1;
    for (int i = 0; i < 1000; i++) {
        char *p = bufor(i);
        if (napraw || i % 3 != 0)
            free(p);
    }
    char *duzy = malloc(8 * 1024 * 1024);
    memset(duzy, 1, 8 * 1024 * 1024);
    free(duzy);
    return 0;
}

/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. */
