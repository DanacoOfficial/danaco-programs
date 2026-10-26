// skill: gdb
// danaco-id: danaco-id-0708
// program: gdb
// plik: assets/zmiana-licznika.c
#include <stdio.h>
int licznik = 3;
static void psuj(void) { licznik -= 8; }
int main(void) { licznik++; psuj(); printf("%d\n", licznik); return 0; }

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `gdb` · danaco-id-0708 · plik `assets/zmiana-licznika.c`
