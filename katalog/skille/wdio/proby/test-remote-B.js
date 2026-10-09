// Wzorzec ALTERNATYWNY: bez ręcznie uruchamianego serwera chromedriver -
// WebdriverIO sam odpala podaną binarkę sterownika przez 'wdio:chromedriverOptions'
// (musi być podana WPROST, bo samodzielne pobieranie przez wdio zawodzi w tej
// piaskownicy sieciowej - patrz test-remote-C.js i SKILL.md).
const { remote } = require('webdriverio');

const CHROME = '/danaco-nexus/danaco-programs/web/chrome/program/linux-153.0.8010.36/chrome-linux64/chrome';
const CHROMEDRIVER = '/danaco-nexus/danaco-programs/web/webdriverio/program/chromedriver';

(async () => {
  const browser = await remote({
    logLevel: 'warn',
    capabilities: {
      browserName: 'chrome',
      'goog:chromeOptions': {
        binary: CHROME,
        args: ['--headless=new', '--no-sandbox', '--disable-gpu'],
      },
      'wdio:chromedriverOptions': {
        binary: CHROMEDRIVER,
      },
    },
  });

  await browser.url('file:///danaco/uzytkownik/admin/tmp/skille-proby/wdio/strona-testowa.html');
  console.log('TYTUL (B):', await browser.getTitle());
  await browser.$('#zapisz').click();
  console.log('STATUS PO (B):', await browser.$('#status').getText());

  await browser.deleteSession();
  console.log('SESJA B ZAMKNIETA POPRAWNIE - AUTOSTART CHROMEDRIVER ZADZIALAL');
})().catch((e) => {
  console.error('BLAD B:', e.message);
  process.exit(1);
});
