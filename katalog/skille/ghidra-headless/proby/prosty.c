#include <stdio.h>

/* Material testowy do ghidra-headless: prosty program C z kilkoma funkcjami,
   zeby analiza miala co znalezc (funkcje, rekurencja, string, petla). */

static long silnia(int n) {
    if (n <= 1) {
        return 1;
    }
    return (long)n * silnia(n - 1);
}

static int suma_kwadratow(int limit) {
    int suma = 0;
    for (int i = 1; i <= limit; i++) {
        suma += i * i;
    }
    return suma;
}

static void przywitaj(const char *imie) {
    printf("Witaj, %s! To material testowy Nexusa.\n", imie);
}

int main(int argc, char **argv) {
    const char *imie = argc > 1 ? argv[1] : "swiecie";
    przywitaj(imie);
    printf("5! = %ld\n", silnia(5));
    printf("suma kwadratow 1..10 = %d\n", suma_kwadratow(10));
    return 0;
}
