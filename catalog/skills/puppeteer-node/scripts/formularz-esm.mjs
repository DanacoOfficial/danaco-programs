// skill: puppeteer-node · danaco-id: danaco-id-1098 · program: puppeteer-node · plik: scripts/formularz-esm.mjs
// Wzór skryptu ESM: puppeteer-core wczytany przez createRequire, wypełnienie i wysłanie formularza.
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const puppeteer = require('puppeteer-core');

const przegladarka = await puppeteer.launch({
  executablePath: process.env.PUPPETEER_EXECUTABLE_PATH,
  args: ['--no-sandbox'],
});
try {
  const strona = await przegladarka.newPage();
  await strona.setContent('<form onsubmit="event.preventDefault(); document.body.dataset.wynik = this.email.value">'
    + '<input name="email"><button>Wyślij</button></form>');
  await strona.type('input[name=email]', process.argv[2] ?? 'biuro@example.com');
  await strona.click('button');
  console.log('wysłano:', await strona.$eval('body', (b) => b.dataset.wynik));
} finally {
  await przegladarka.close();
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
