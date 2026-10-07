import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: './tests', timeout: 10_000, workers: 4, reporter: 'dot',
  use: { baseURL: 'file://' + process.cwd() + '/' },
  projects: [{ name: 'chromium', use: { browserName: 'chromium' } }],
});
