#include <stdio.h>
struct konfig { int progi[8]; int limit; };
static struct konfig cfg = { {0}, 100 };
void wczytaj_progi(int n) { for (int i = 0; i <= n; i++) cfg.progi[i] = i * 10; }  /* błąd: <= zamiast < */
int main(void) {
    wczytaj_progi(8);
    /* ... dużo dalej w programie ... */
    if (cfg.limit != 100) { printf("limit uszkodzony: %d\n", cfg.limit); return 1; }
    puts("ok"); return 0;
}
