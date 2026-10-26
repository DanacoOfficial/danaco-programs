#!/bin/bash
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/drzewo-rzutowan.sh
# Tworzy drzewo próbne TypeScript z rzutowaniami JSON.parse(...) as Faktura do zamiany regułami ast-grep.
# Użycie: drzewo-rzutowan.sh KATALOG [LICZBA_PLIKOW] [FUNKCJI_NA_PLIK]
#   w katalogu src/ powstają pliki obsluga1.ts, obsluga2.ts itd.; co czwarta funkcja używa
#   rzutowania przez unknown; zakłada, że src/faktura.gen.ts już istnieje (zbuduj-typy.sh -o src)
set -euo pipefail
katalog=${1:?podaj katalog}
plikow=${2:-3}
funkcji=${3:-4}
[ -f "$katalog/src/faktura.gen.ts" ] || { echo "brak $katalog/src/faktura.gen.ts" >&2; exit 2; }
for ((i = 1; i <= plikow; i++)); do
  {
    echo 'import { Convert } from "./faktura.gen.ts";'
    echo 'import type { Faktura } from "./faktura.gen.ts";'
    echo
    echo "export const pusta$i: Faktura[] = [];"
    echo "export const konwerter$i = Convert;"
    for ((j = 1; j <= funkcji; j++)); do
      echo
      echo "export function obsluz${i}_$j(tekst: string): string {"
      if ((j % 4 == 3)); then
        echo "  const f = JSON.parse(tekst) as unknown as Faktura;"
      else
        echo "  const f = JSON.parse(tekst) as Faktura;"
      fi
      echo "  return f.numer;"
      echo "}"
    done
  } > "$katalog/src/obsluga$i.ts"
done
printf '{"compilerOptions":{"strict":true,"noEmit":true,"allowImportingTsExtensions":true,"target":"es2022","module":"esnext","moduleResolution":"bundler"},"include":["src"]}\n' > "$katalog/tsconfig.json"
echo "zapisano $plikow plików po $funkcji funkcji w $katalog/src"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/drzewo-rzutowan.sh`
