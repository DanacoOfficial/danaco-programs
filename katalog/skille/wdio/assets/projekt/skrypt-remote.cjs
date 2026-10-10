// skill: wdio
// danaco-id: danaco-id-1060
// program: wdio
// plik: assets/projekt/skrypt-remote.cjs
// Jednorazowy skrypt bez runnera: biblioteka webdriverio przez NODE_PATH, zawsze deleteSession w finally.
// Użycie: NODE_PATH=/danaco-nexus/danaco-programs/web/webdriverio/srodowisko/node_modules node skrypt-remote.cjs ADRES
const { remote } = require('webdriverio');
const { execSync } = require('node:child_process');
const CHROME = execSync('readlink -f /danaco-nexus/danaco-programs/bin/chrome').toString().trim();

(async () => {
  const browser = await remote({
    logLevel: 'warn',
    capabilities: {
      browserName: 'chrome',
      'goog:chromeOptions': { binary: CHROME, args: ['--headless=new', '--no-sandbox'] },
      'wdio:chromedriverOptions': { binary: '/danaco-nexus/danaco-programs/web/webdriverio/program/chromedriver' },
    },
  });
  try {
    await browser.url(process.argv[2]);
    await browser.$('#email').setValue('jan@example.com');
    await browser.$('[data-testid="zamow"]').click();
    await browser.$('#komunikat').waitUntil(async function () {
      return (await this.getText()).startsWith('Zamówiono');
    });
    console.log(await browser.$('#komunikat').getText());
    await browser.saveScreenshot('po.png');
  } finally {
    await browser.deleteSession();
  }
})();

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `wdio` · danaco-id-1060 · plik `assets/projekt/skrypt-remote.cjs`
