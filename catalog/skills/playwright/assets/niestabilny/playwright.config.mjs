// skill: playwright
// danaco-id: danaco-id-1046
// program: playwright
// plik: assets/niestabilny/playwright.config.mjs
import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: './tests', timeout: 10_000, workers: 4, reporter: 'dot',
  use: { baseURL: 'file://' + process.cwd() + '/' },
  projects: [{ name: 'chromium', use: { browserName: 'chromium' } }],
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `playwright` · danaco-id-1046 · plik `assets/niestabilny/playwright.config.mjs`
