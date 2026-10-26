// skill: wdio
// danaco-id: danaco-id-1060
// program: wdio
// plik: assets/projekt/wdio.conf.mjs
// Konfiguracja WebdriverIO na serwerze bez ekranu: Chrome for Testing i lokalny chromedriver.
import { execSync } from 'node:child_process';
const CHROME = execSync('readlink -f /danaco-nexus/danaco-programs/bin/chrome').toString().trim();
export const config = {
  runner: 'local',
  autoXvfb: false,
  specs: ['./test/**/*.e2e.mjs'],
  maxInstances: 2,
  capabilities: [{
    browserName: 'chrome',
    'goog:chromeOptions': { binary: CHROME, args: ['--headless=new', '--no-sandbox', '--window-size=1280,900'] },
    'wdio:chromedriverOptions': { binary: '/danaco-nexus/danaco-programs/web/webdriverio/program/chromedriver' },
  }],
  baseUrl: process.env.BAZA || 'http://127.0.0.1:8080',
  logLevel: 'warn',
  waitforTimeout: 5000,
  framework: 'mocha',
  reporters: ['spec'],
  mochaOpts: { timeout: 60000 },
  afterTest: async (test, ctx, { passed }) => {
    if (!passed) await browser.saveScreenshot('./bledy/' + test.title.replace(/\W+/g, '_') + '.png');
  },
};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `wdio` · danaco-id-1060 · plik `assets/projekt/wdio.conf.mjs`
