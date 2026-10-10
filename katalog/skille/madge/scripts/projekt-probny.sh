#!/bin/sh
# skill: madge
# danaco-id: danaco-id-0778
# program: madge
# plik: scripts/projekt-probny.sh
# Tworzy projekt TypeScript w katalogu z argumentu: cykl ui/widok <-> dane/repo, sierota, alias @/ z tsconfig.json.
set -eu
cel=${1:?podaj katalog docelowy}
mkdir -p "$cel/src/ui" "$cel/src/dane" "$cel/src/lib"
printf "import { zapisz } from '../dane/repo';\nexport const widok = () => zapisz();\n" > "$cel/src/ui/widok.ts"
printf "import { widok } from '../ui/widok';\nexport const zapisz = () => widok;\n" > "$cel/src/dane/repo.ts"
printf "export const sierota = 1;\n" > "$cel/src/sierota.ts"
printf "import './ui/widok';\nimport { pomoc } from '@/lib/pomoc';\nexport const start = pomoc;\n" > "$cel/src/index.ts"
printf "export const pomoc = 1;\n" > "$cel/src/lib/pomoc.ts"
printf '{"compilerOptions":{"baseUrl":".","paths":{"@/*":["src/*"]}}}\n' > "$cel/tsconfig.json"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `madge` · danaco-id-0778 · plik `scripts/projekt-probny.sh`
