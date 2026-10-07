#include <stdio.h>
#include <stdlib.h>
#include <string.h>
/* Skleja imię i nazwisko. Błąd: brak miejsca na '\0' (off-by-one). Awaria następuje DALEJ, w free(). */
char *pelne(const char *i, const char *n) {
    size_t d = strlen(i) + 1 + strlen(n);          /* powinno być + 1 na terminator */
    char *w = malloc(d);
    sprintf(w, "%s %s", i, n);
    return w;
}
int main(void) {
    char *lista[64];
    for (int k = 0; k < 64; k++) lista[k] = pelne("Grzegorz", "Brzęczyszczykiewicz");
    for (int k = 0; k < 64; k++) free(lista[k]);
    puts("koniec");
    return 0;
}
