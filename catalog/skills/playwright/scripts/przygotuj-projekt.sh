#!/usr/bin/env bash
# skill: playwright
# danaco-id: danaco-id-1046
# program: playwright
# plik: scripts/przygotuj-projekt.sh
# Przygotowuje katalog projektu do `playwright test` na Nexusie:
#  - package.json (type: module), lokalny @playwright/test w TEJ SAMEJ wersji co globalny (1.63.0),
#    bo globalna binarka + lokalny moduł = błąd „two different versions of @playwright/test”;
#  - szablon playwright.config.mjs i przykładowy test, jeśli ich nie ma.
# Użycie: przygotuj-projekt.sh KATALOG [--bez-szablonu]
set -euo pipefail
KAT="${1:?podaj katalog projektu}"; SZABLON=1; [ "${2:-}" = "--bez-szablonu" ] && SZABLON=0
WERSJA="$(/danaco-nexus/danaco-programs/code/node/bin/playwright --version | awk '{print $2}')"
mkdir -p "$KAT"; cd "$KAT"

[ -f package.json ] || printf '{"name":"e2e","private":true,"type":"module"}\n' > package.json
if [ ! -x node_modules/.bin/playwright ] || \
   [ "$(node -p "require('./node_modules/@playwright/test/package.json').version" 2>/dev/null)" != "$WERSJA" ]; then
  npm install -D --no-audit --no-fund --loglevel=error "@playwright/test@$WERSJA" >/dev/null
fi

if [ "$SZABLON" = 1 ] && [ ! -f playwright.config.mjs ] && [ ! -f playwright.config.js ] && [ ! -f playwright.config.ts ]; then
  mkdir -p tests
  cat > playwright.config.mjs <<'EOF'
import { defineConfig, devices } from '@playwright/test';
const BASE = process.env.BASE_URL || 'http://127.0.0.1:19000';
export default defineConfig({
  testDir: './tests',
  timeout: 15_000,
  expect: { timeout: 5_000 },
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  workers: Number(process.env.PW_WORKERS || 2),
  reporter: [['list'], ['json', { outputFile: 'wyniki/wynik.json' }]],
  outputDir: 'wyniki/artefakty',
  use: { baseURL: BASE, trace: 'retain-on-failure', screenshot: 'only-on-failure', locale: 'pl-PL' },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  // webServer: { command: 'npm run preview -- --port 19000 --strictPort', url: BASE, reuseExistingServer: !process.env.CI },
});
EOF
  [ -n "$(ls tests 2>/dev/null)" ] || cat > tests/dym.spec.mjs <<'EOF'
import { test, expect } from '@playwright/test';
test('strona główna odpowiada i ma tytuł', async ({ page }) => {
  const odp = await page.goto('/');
  expect(odp.status()).toBeLessThan(400);
  await expect(page).toHaveTitle(/.+/);
});
EOF
fi
echo "gotowe: $(pwd) – @playwright/test $(node -p "require('./node_modules/@playwright/test/package.json').version")"
echo "uruchom: cd $(pwd) && PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright node_modules/.bin/playwright test"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `playwright` · danaco-id-1046 · plik `scripts/przygotuj-projekt.sh`
