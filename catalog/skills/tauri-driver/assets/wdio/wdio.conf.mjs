// skill: tauri-driver
// danaco-id: danaco-id-1056
// program: tauri-driver
// plik: assets/wdio/wdio.conf.mjs
// WebdriverIO dla aplikacji Tauri przez most tauri-driver. Port mostu i binarka ze zmiennych.
export const config = {
  runner: 'local',
  autoXvfb: false,
  hostname: '127.0.0.1',
  port: Number(process.env.WD_PORT),
  specs: ['./test/**/*.e2e.mjs'],
  maxInstances: 1,
  capabilities: [{ 'tauri:options': { application: process.env.APLIKACJA } }],
  logLevel: 'warn',
  outputDir: './logi',
  framework: 'mocha',
  reporters: ['spec'],
  mochaOpts: { ui: 'bdd', timeout: 60000 },
  afterTest: async (test, ctx, { passed }) => {
    if (!passed) await browser.saveScreenshot(`./logi/awaria-${test.title.replace(/\W+/g, '_')}.png`);
  },
};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `tauri-driver` · danaco-id-1056 · plik `assets/wdio/wdio.conf.mjs`
