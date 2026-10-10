#!/usr/bin/env bash
# skill: scip-typescript
# danaco-id: danaco-id-0874
# program: scip-typescript
# plik: scripts/projekt-probny.sh
#
# Tworzy w bieżącym katalogu mały projekt TypeScript bez zależności: src/ceny.ts z funkcją
# cenaBrutto i src/main.ts, który ją importuje. Z opcją --tsconfig dopisuje tsconfig.json.
# Użycie: projekt-probny.sh [--tsconfig]
set -euo pipefail

mkdir -p src
printf 'export function cenaBrutto(netto: number, vat = 0.23): number {\n  return Math.round(netto * (1 + vat) * 100) / 100;\n}\n' > src/ceny.ts
printf 'import { cenaBrutto } from "./ceny";\nconsole.log(cenaBrutto(100));\n' > src/main.ts
if [ "${1:-}" = "--tsconfig" ]; then
  printf '{"compilerOptions":{"strict":true,"target":"ES2022","module":"ESNext","moduleResolution":"bundler"},"include":["src"]}\n' > tsconfig.json
fi
echo "projekt próbny: $PWD"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scip-typescript` · danaco-id-0874 · plik `scripts/projekt-probny.sh`
