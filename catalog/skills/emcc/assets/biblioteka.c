// skill: emcc
// danaco-id: danaco-id-0700
// program: emcc
// plik: assets/biblioteka.c
/* Wzór modułu bibliotecznego: liczby, napisy i tablica; budowa w references/eksport-i-hosty.md. */
#include <stdint.h>
#include <string.h>
#include <emscripten.h>

EMSCRIPTEN_KEEPALIVE
int32_t suma_dwoch(int32_t a, int32_t b) {
    return a + b;
}

EMSCRIPTEN_KEEPALIVE
int32_t dlugosc_napisu(const char *napis) {
    return (int32_t)strlen(napis);
}

EMSCRIPTEN_KEEPALIVE
int64_t suma_tablicy(const int32_t *dane, int32_t liczba) {
    int64_t suma = 0;
    for (int32_t i = 0; i < liczba; i++) {
        suma += dane[i];
    }
    return suma;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `emcc` · danaco-id-0700 · plik `assets/biblioteka.c`
