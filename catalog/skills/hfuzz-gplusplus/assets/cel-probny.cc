// skill: hfuzz-gplusplus
// danaco-id: danaco-id-1020
// program: hfuzz-g++
// plik: assets/cel-probny.cc
// Cel próbny dla hfuzz-g++: awaria (przepełnienie bufora na stosie) tylko dla wejścia zaczynającego się od DANACO,
// z bajtami 6 i 7 równymi 0xBE 0xEF i długością co najmniej 12.
// Kompilacja: hfuzz-g++ -O1 -g -fsanitize=address cel-probny.cc -o cel
#include <stdint.h>
#include <string.h>
#include <stddef.h>

static void kopiuj(const uint8_t *dane, size_t rozmiar) {
    char bufor[8];
    memcpy(bufor, dane, rozmiar);
    (void)bufor;
}

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *dane, size_t rozmiar) {
    if (rozmiar >= 12 && memcmp(dane, "DANACO", 6) == 0 && dane[6] == 0xBE && dane[7] == 0xEF) {
        kopiuj(dane + 8, rozmiar - 8);
    }
    return 0;
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `hfuzz-gplusplus` · danaco-id-1020 · plik `assets/cel-probny.cc`
