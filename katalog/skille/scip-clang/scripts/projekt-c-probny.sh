#!/usr/bin/env bash
# skill: scip-clang
# danaco-id: danaco-id-0870
# program: scip-clang
# plik: scripts/projekt-c-probny.sh
#
# Tworzy w bieżącym katalogu mały projekt C (ceny.h, ceny.c z funkcją brutto, main.c, który ją
# wywołuje, zly.c z brakującym nagłówkiem) oraz dwie bazy poleceń kompilacji w formacie
# compile_commands.json: dobra.json (ceny.c, main.c) i z-bledem.json (zly.c, main.c).
# Użycie: projekt-c-probny.sh
set -euo pipefail

printf 'double brutto(double netto);\n' > ceny.h
printf '#include "ceny.h"\ndouble brutto(double netto) { return netto * 1.23; }\n' > ceny.c
printf '#include <stdio.h>\n#include "ceny.h"\nint main(void) { printf("%%.2f\\n", brutto(100.0)); return 0; }\n' > main.c
printf '#include "brak.h"\nint f(void) { return g(); }\n' > zly.c
wpis() { printf '{"directory":"%s","file":"%s","arguments":["cc","-c","%s"]}' "$PWD" "$1" "$1"; }
printf '[%s,%s]\n' "$(wpis ceny.c)" "$(wpis main.c)" > dobra.json
printf '[%s,%s]\n' "$(wpis zly.c)" "$(wpis main.c)" > z-bledem.json
echo "projekt próbny: $PWD"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scip-clang` · danaco-id-0870 · plik `scripts/projekt-c-probny.sh`
