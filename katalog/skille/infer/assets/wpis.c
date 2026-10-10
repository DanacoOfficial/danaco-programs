/* skill: infer
 * danaco-id: danaco-id-0732
 * program: infer
 * plik: assets/wpis.c
 */
#include <stdlib.h>
#include <string.h>
struct wpis { char *nazwa; int n; };
struct wpis *nowy(const char *s) {
  struct wpis *w = malloc(sizeof *w);
  w->nazwa = strdup(s);
  w->n = 0;
  return w;
}
int policz(const char *s) {
  struct wpis *w = nowy(s);
  return (int) strlen(w->nazwa);
}
/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
 * Skill `infer` · danaco-id-0732 · plik `assets/wpis.c`
 */
