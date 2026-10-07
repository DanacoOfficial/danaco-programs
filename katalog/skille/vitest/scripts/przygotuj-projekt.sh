#!/usr/bin/env bash
# Przygotowuje projekt JS/TS do testów vitest z pokryciem i (opcjonalnie) środowiskiem DOM.
# Instaluje LOKALNIE vitest w tej samej wersji co globalny (5.0.0) + @vitest/coverage-v8 tej samej
# wersji – globalny vitest nie widzi wtyczek z node_modules projektu.
# Użycie: przygotuj-projekt.sh KATALOG [--dom] [--bez-szablonu]
set -euo pipefail
KAT="${1:?podaj katalog projektu}"; shift
DOM=0; SZABLON=1
for a in "$@"; do case "$a" in --dom) DOM=1;; --bez-szablonu) SZABLON=0;; esac; done
WERSJA="$(vitest --version | sed -E 's#vitest/([0-9.]+).*#\1#')"
mkdir -p "$KAT"; cd "$KAT"
[ -f package.json ] || printf '{"name":"projekt","private":true,"type":"module","scripts":{"test":"vitest run","test:cov":"vitest run --coverage"}}\n' > package.json
PAKIETY=("vitest@$WERSJA" "@vitest/coverage-v8@$WERSJA")
[ "$DOM" = 1 ] && PAKIETY+=("happy-dom" "@testing-library/dom" "@testing-library/user-event")
pnpm add -D --silent "${PAKIETY[@]}" >/dev/null
if [ "$SZABLON" = 1 ] && ! ls vitest.config.* vite.config.* >/dev/null 2>&1; then
  cat > vitest.config.ts <<'CFG'
import { defineConfig } from 'vitest/config';
export default defineConfig({
  test: {
    include: ['src/**/*.test.{ts,js,tsx,jsx}', 'test/**/*.test.{ts,js,tsx,jsx}'],
    environment: 'node',              // plik DOM: komentarz // @vitest-environment happy-dom
    restoreMocks: true,               // atrapy przywracane po każdym teście – brak przecieków stanu
    unstubGlobals: true, unstubEnvs: true,
    testTimeout: 5_000,
    coverage: {
      provider: 'v8',
      include: ['src/**/*.{ts,js,tsx,jsx}'],
      exclude: ['**/*.test.*', '**/*.bench.*', '**/*.d.ts', 'src/**/index.{ts,js}'],
      reporter: ['text-summary', 'json-summary', 'html'],
      reportsDirectory: 'wyniki/pokrycie',
      thresholds: { lines: 80, branches: 75, functions: 80, statements: 80 },
    },
  },
});
CFG
fi
echo "gotowe: $(pwd) – vitest $(node -p "require('./node_modules/vitest/package.json').version") lokalnie; uruchamiaj: pnpm exec vitest run"
