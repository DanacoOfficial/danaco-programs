#!/bin/bash
# skill: clang-tidy · danaco-id-0667 · program: clang-tidy · plik: scripts/projekt-probny.sh
# Tworzy w bieżącym katalogu projekt C z Makefile ($(CC)) i trzema celowymi błędami:
# zmienna niezainicjalizowana w gałęzi (main.c:8), wyciek pamięci k (main.c:17), malloc bez sprawdzenia.
set -euo pipefail
cat > main.c <<'C'
#include <stdlib.h>
#include <string.h>

int sprawdz(int tryb) {
	int x;
	if (tryb > 0)
		x = 1;
	return x == 1;
}

int main(int argc, char **argv) {
	char *k = malloc(16);
	strcpy(k, "abc");
	int *d = malloc(4 * sizeof(int));
	d[0] = argc;
	free(d);
	return sprawdz(argc - 1) + (argv[0][0] == k[0]);
}
C
printf 'CC ?= cc\nCFLAGS ?= -O0 -g\nprog: main.o\n\t$(CC) $(CFLAGS) -o $@ $^\nmain.o: main.c\n\t$(CC) $(CFLAGS) -c -o $@ $<\nclean:\n\trm -f prog main.o\n.PHONY: clean\n' > Makefile

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
