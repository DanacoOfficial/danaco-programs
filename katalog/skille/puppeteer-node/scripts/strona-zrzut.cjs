// skill: puppeteer-node · danaco-id: danaco-id-1098 · program: puppeteer-node · plik: scripts/strona-zrzut.cjs
// Otwiera stronę, czeka na selektor, wypisuje tytuł i tekst elementu, zapisuje PNG i opcjonalnie PDF.
'use strict';
const puppeteer = require('puppeteer-core');

const [adres, selektor = 'body', png = 'zrzut.png', pdf] = process.argv.slice(2);
if (!adres) {
  console.error('użycie: puppeteer-node strona-zrzut.cjs <adres> [selektor] [plik.png] [plik.pdf]');
  process.exit(2);
}

(async () => {
  const przegladarka = await puppeteer.launch({
    executablePath: process.env.PUPPETEER_EXECUTABLE_PATH,
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  });
  try {
    const strona = await przegladarka.newPage();
    await strona.setViewport({ width: 1280, height: 800 });
    const odpowiedz = await strona.goto(adres, { waitUntil: 'networkidle0', timeout: 30000 });
    if (odpowiedz && !odpowiedz.ok()) throw new Error(`HTTP ${odpowiedz.status()} dla ${adres}`);
    await strona.waitForSelector(selektor, { timeout: 10000 });
    console.log(`tytuł: ${await strona.title()}`);
    console.log(`tekst: ${(await strona.$eval(selektor, (e) => e.textContent)).trim().slice(0, 200)}`);
    await strona.screenshot({ path: png, fullPage: true });
    if (pdf) await strona.pdf({ path: pdf, format: 'A4', printBackground: true });
  } catch (blad) {
    console.error(`błąd: ${blad.message}`);
    process.exitCode = 1;
  } finally {
    await przegladarka.close();
  }
})();

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
