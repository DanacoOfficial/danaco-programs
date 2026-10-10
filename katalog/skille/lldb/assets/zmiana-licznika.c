// skill: lldb
// danaco-id: danaco-id-0775
// program: lldb
// plik: assets/zmiana-licznika.c
#include <stdio.h>
int licznik = 3;
static void psuj(void) { licznik -= 8; }
int main(void) { licznik++; psuj(); printf("%d\n", licznik); return 0; }

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `lldb` · danaco-id-0775 · plik `assets/zmiana-licznika.c`
