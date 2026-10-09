// Wzorzec ZALECANY: własny serwer chromedriver uruchomiony ręcznie
// (chromedriver --port=9515), potem podłączenie standalone remote() z pakietu
// "webdriverio" (nie CLI wdio run - w tym środowisku brakuje pakietów runnera,
// patrz SKILL.md). Uruchomienie:
//   /danaco-nexus/danaco-programs/web/webdriverio/program/chromedriver --port=9515 &
//   NODE_PATH=/danaco-nexus/danaco-programs/web/webdriverio/srodowisko/node_modules \
//     env -u DISPLAY node test-remote-A.js
const { remote } = require('webdriverio');

const CHROME = '/danaco-nexus/danaco-programs/web/chrome/program/linux-153.0.8010.36/chrome-linux64/chrome';

(async () => {
  const browser = await remote({
    hostname: '127.0.0.1',
    port: 9515,
    path: '/',
    logLevel: 'warn',
    capabilities: {
      browserName: 'chrome',
      'goog:chromeOptions': {
        binary: CHROME,
        args: ['--headless=new', '--no-sandbox', '--disable-gpu'],
      },
    },
  });

  await browser.url('file:///danaco/uzytkownik/admin/tmp/skille-proby/wdio/strona-testowa.html');
  console.log('TYTUL:', await browser.getTitle());
  console.log('STATUS PRZED:', await browser.$('#status').getText());

  await browser.$('#zapisz').click();
  const po = await browser.$('#status').getText();
  console.log('STATUS PO KLIKNIECIU:', po);

  await browser.saveScreenshot('/danaco-nexus/danaco-user/admin/tmp/skille-proby/wdio/zrzut-A.png');
  console.log('ZRZUT ZAPISANY');

  try {
    if (po !== 'Zapisano-BLAD-CELOWY') {
      throw new Error('Asercja celowo nietrafiona - oczekiwano innej wartosci niz jest naprawde');
    }
  } catch (e) {
    console.log('OCZEKIWANY BLAD ASERCJI ZLAPANY:', e.message);
  }

  await browser.deleteSession();
  console.log('SESJA ZAMKNIETA POPRAWNIE');
})().catch((e) => {
  console.error('BLAD:', e.message);
  process.exit(1);
});
