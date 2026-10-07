/* skill: joern-parse | danaco-id: danaco-id-0067 | program: joern-parse | plik: assets/podatny.c */ #include <string.h>
#include <stdlib.h>
void kopiuj(char *wejscie) {
    char bufor[16];
    strcpy(bufor, wejscie);
}
int main(int argc, char **argv) {
    if (argc > 1) {
        kopiuj(argv[1]);
    }
    char *p = malloc(10);
    free(p);
    free(p);
    return 0;
}

/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. */
/* Skill `joern-parse` · danaco-id-0067 · plik `assets/podatny.c` */
