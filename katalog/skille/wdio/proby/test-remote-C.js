// PUŁAPKA POTWIERDZONA TESTEM: bez podania ścieżki do binarki chromedriver,
// WebdriverIO próbuje SAMO pobrać pasujący sterownik z sieci - w piaskownicy
// Nexusa (ruch wychodzący tylko przez proxy 127.0.0.1:3128) kończy się to
// czytelnym, ale trwałym błędem "Failed downloading chromedriver...". Zawsze
// podawaj 'wdio:chromedriverOptions': {binary: ...} jak w test-remote-B.js.
const { remote } = require('webdriverio');

const CHROME = '/danaco-nexus/danaco-programs/web/chrome/program/linux-153.0.8010.36/chrome-linux64/chrome';

(async () => {
  const browser = await remote({
    logLevel: 'warn',
    capabilities: {
      browserName: 'chrome',
      'goog:chromeOptions': {
        binary: CHROME,
        args: ['--headless=new', '--no-sandbox'],
      },
      // celowo BRAK 'wdio:chromedriverOptions' - to jest test pułapki
    },
  });
  console.log('NIEOCZEKIWANY SUKCES - sesja ruszyla bez podania sciezki sterownika');
  await browser.deleteSession();
})().catch((e) => {
  console.error('BLAD C (oczekiwany - samodzielne pobieranie zawodzi):', e.message);
  process.exit(1);
});
