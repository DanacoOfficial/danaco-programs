// Test sesji Android BEZ podlaczonego urzadzenia/emulatora - taka jest realna
// sytuacja na tym serwerze (potwierdzone: brak binarki "emulator" w Android
// SDK, "adb devices" zwraca pusta liste). connectionRetryCount:0 jest
// KLUCZOWE - bez tego WebdriverIO ponawia proby polaczenia, kazda czekajac
// pelne ~20 s na wyszukanie urzadzenia po stronie appium/uiautomator2, wiec
// calkowity czas oczekiwania wielokrotnie przekracza pojedynczy, oczekiwany
// limit czasu (patrz SKILL.md, pulapka "kompensacja ponowien").
const { remote } = require('webdriverio');

const start = Date.now();
(async () => {
  const browser = await remote({
    hostname: '127.0.0.1',
    port: 4725,
    path: '/',
    logLevel: 'warn',
    connectionRetryCount: 0,
    capabilities: {
      platformName: 'Android',
      'appium:automationName': 'UiAutomator2',
      'appium:deviceName': 'nexus-test',
    },
  });
  console.log('NIEOCZEKIWANY SUKCES');
  await browser.deleteSession();
})().catch((e) => {
  console.error('BLAD (oczekiwany, brak urzadzenia), po', Date.now() - start, 'ms:', e.message);
  process.exit(1);
});
