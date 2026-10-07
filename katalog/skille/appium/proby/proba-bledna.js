// Test walidacji protokolu WebDriver/Appium: brak wymaganej capability
// "platformName" jest odrzucany NATYCHMIAST po stronie serwera, jeszcze przed
// jakakolwiek proba wyszukania urzadzenia - szybki, deterministyczny blad,
// w odroznieniu od proby-sesji-bez-retry.js (ktora czeka pelne ~20 s, bo
// capabilities sa poprawne, tylko urzadzenia nie ma).
const { remote } = require('webdriverio');

(async () => {
  const browser = await remote({
    hostname: '127.0.0.1',
    port: 4725,
    path: '/',
    logLevel: 'silent',
    capabilities: { 'appium:automationName': 'UiAutomator2' },
  });
  console.log('NIEOCZEKIWANY SUKCES');
})().catch((e) => {
  console.error('BLAD (oczekiwany, brak platformName):', e.message);
  process.exit(1);
});
