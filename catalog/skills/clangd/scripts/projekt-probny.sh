#!/bin/bash
# skill: clangd · danaco-id-0668 · program: clangd · plik: scripts/projekt-probny.sh
# Tworzy w bieżącym katalogu plik m.c, który kompiluje się tylko z -Iinclude (nagłówek include/konfig.h).
set -euo pipefail
mkdir -p include
printf '#define WERSJA 3\n' > include/konfig.h
printf '#include "konfig.h"\nint main(void) { return WERSJA; }\n' > m.c

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
