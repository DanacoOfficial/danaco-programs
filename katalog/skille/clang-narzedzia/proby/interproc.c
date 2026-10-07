#include <stdlib.h>
struct Wezel { int wartosc; struct Wezel *nastepny; };
struct Wezel* znajdz(struct Wezel *lista, int szukana) {
    while (lista) {
        if (lista->wartosc == szukana) return lista;
        lista = lista->nastepny;
    }
    return NULL;
}
int main(void) {
    struct Wezel a = {1, NULL};
    struct Wezel *wynik = znajdz(&a, 99);
    return wynik->wartosc;
}
