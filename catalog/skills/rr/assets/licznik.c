/* skill: rr
 * danaco-id: danaco-id-0852
 * program: rr
 * plik: assets/licznik.c
 * Program próbny: psuj() nadpisuje licznik, main kończy się kodem 3. */
int licznik = 0;
void psuj(int *x) { *x = 42; }
int main(void) {
  for (int i = 0; i < 5; i++) licznik += i;
  psuj(&licznik);
  return licznik == 10 ? 0 : 3;
}
/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
 * Skill `rr` · danaco-id-0852 · plik `assets/licznik.c` */
