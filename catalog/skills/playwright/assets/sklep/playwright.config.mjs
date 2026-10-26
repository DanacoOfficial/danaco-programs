// skill: playwright
// danaco-id: danaco-id-1046
// program: playwright
// plik: assets/sklep/playwright.config.mjs
// Konfiguracja wzorcowa dla projektu klienta (sprawdzona 01.10.2026 na Nexusie).
import { defineConfig, devices } from '@playwright/test';

const PORT = Number(process.env.PORT || 19001);
const BASE = `http://127.0.0.1:${PORT}`;

export default defineConfig({
  testDir: './tests',
  timeout: 15_000,                 // limit na cały test
  expect: { timeout: 5_000 },      // limit na jedną asercję web-first
  fullyParallel: true,
  forbidOnly: !!process.env.CI,    // test.only w CI = błąd, nie cichy brak testów
  retries: process.env.CI ? 1 : 0, // ponowienie tylko w CI; test „flaky” jest raportowany osobno
  workers: Number(process.env.PW_WORKERS || 2), // współdzielony serwer: nie zajmuj wszystkich rdzeni
  reporter: [['list'], ['json', { outputFile: 'wyniki/wynik.json' }],
             ['html', { outputFolder: 'wyniki/raport-html', open: 'never' }]],
  outputDir: 'wyniki/artefakty',
  use: {
    baseURL: BASE,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'off',
    locale: 'pl-PL',
    timezoneId: 'Europe/Warsaw',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } },
    { name: 'telefon', use: { ...devices['Pixel 7'] } },
  ],
  webServer: {
    command: `PORT=${PORT} node app/serwer.mjs`,
    url: BASE,
    reuseExistingServer: !process.env.CI,
    timeout: 20_000,
  },
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `playwright` · danaco-id-1046 · plik `assets/sklep/playwright.config.mjs`
