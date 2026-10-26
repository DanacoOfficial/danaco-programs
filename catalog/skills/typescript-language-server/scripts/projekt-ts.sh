#!/bin/sh
# skill: typescript-language-server
# danaco-id: danaco-id-0903
# program: typescript-language-server
# plik: scripts/projekt-ts.sh
# Tworzy projekt TypeScript w katalogu z argumentu: src/vat.ts (funkcja brutto) i src/main.ts z błędem typu w wierszu 3.
set -eu
cel=${1:?podaj katalog docelowy}
mkdir -p "$cel/src"
printf '{"compilerOptions":{"strict":true,"target":"es2022","module":"esnext","moduleResolution":"bundler"},"include":["src"]}\n' \
  > "$cel/tsconfig.json"
printf 'export function brutto(netto: number, stawka: number): number {\n  return netto * (1 + stawka);\n}\n' > "$cel/src/vat.ts"
printf 'import { brutto } from "./vat";\nconst a = brutto(100, 0.23);\nconst b: string = brutto(50, 0.08);\nexport { a, b };\n' \
  > "$cel/src/main.ts"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `typescript-language-server` · danaco-id-0903 · plik `scripts/projekt-ts.sh`
