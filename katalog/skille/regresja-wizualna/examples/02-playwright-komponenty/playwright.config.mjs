import { defineConfig, devices } from '@playwright/test';
export default defineConfig({
  testDir: './tests',
  snapshotPathTemplate: '{testDir}/__wzorce__/{projectName}/{arg}{ext}',   // wzorce per silnik, czytelne nazwy
  workers: 2,
  reporter: [['list']],
  expect: {
    toHaveScreenshot: {
      animations: 'disabled',     // domyślne, ale jawnie: animacje CSS zatrzymane na końcu, nieskończone – na początku
      caret: 'hide',
      scale: 'css',               // 1 px CSS = 1 px obrazu niezależnie od DPR
      maxDiffPixelRatio: 0,       // komponenty: zero tolerancji…
      threshold: 0.2,             // …ale per piksel tolerancja wygładzania krawędzi (YIQ, 0–1)
    },
  },
  use: { baseURL: 'http://127.0.0.1:19046', locale: 'pl-PL', timezoneId: 'Europe/Warsaw' },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'telefon', use: { ...devices['Pixel 7'] } },
  ],
  webServer: { command: 'python3 -u -m http.server 19046 --bind 127.0.0.1 --directory strona', url: 'http://127.0.0.1:19046/index.html', reuseExistingServer: false },
});
