// skill: afl-fuzz
// danaco-id: danaco-id-1000
// program: afl-fuzz
// plik: assets/cel-przyklad.c
/* Cel pokazowy: czyta stdin i przerywa program, gdy dane zaczynają się od trzech bajtów FUZ. */
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    char bufor[16] = {0};
    size_t odczytano = fread(bufor, 1, sizeof(bufor), stdin);

    if (odczytano >= 3 && bufor[0] == 'F' && bufor[1] == 'U' && bufor[2] == 'Z') {
        abort();
    }
    return 0;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `afl-fuzz` · danaco-id-1000 · plik `assets/cel-przyklad.c`
