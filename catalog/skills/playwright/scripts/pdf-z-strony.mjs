#!/usr/bin/env node
// skill: playwright
// danaco-id: danaco-id-1046
// program: playwright
// plik: scripts/pdf-z-strony.mjs
// PDF ze strony (także SPA po wykonaniu JS) z kontrolą nad drukiem: format, marginesy,
// stopka z numeracją, CSS @media print, oczekiwanie na fonty i dane. Tylko Chromium.
// Użycie:
//   node pdf-z-strony.mjs URL wynik.pdf [--format A4] [--margines 15mm] [--poziomo]
//        [--czekaj-na 'SELEKTOR'] [--stopka] [--tlo]
import { createRequire } from 'node:module';
const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
const { chromium } = require('playwright');

const a = process.argv.slice(2);
const [url, wynik] = a;
if (!url || !wynik) { console.error('użycie: pdf-z-strony.mjs URL wynik.pdf [opcje]'); process.exit(2); }
const opt = (n, d) => (a.includes(n) ? a[a.indexOf(n) + 1] : d);
const m = opt('--margines', '15mm');

const browser = await chromium.launch();
const page = await browser.newPage({ locale: 'pl-PL' });
const t0 = Date.now();
const odp = await page.goto(url, { waitUntil: 'networkidle' });
if (!odp || odp.status() >= 400) { console.error('HTTP', odp?.status()); process.exit(1); }
if (opt('--czekaj-na')) await page.locator(opt('--czekaj-na')).first().waitFor();
await page.evaluate(() => document.fonts.ready);            // bez tego PDF bywa z fontem zastępczym
await page.emulateMedia({ media: 'print' });
const stopka = a.includes('--stopka');
await page.pdf({
  path: wynik,
  format: opt('--format', 'A4'),
  landscape: a.includes('--poziomo'),
  printBackground: a.includes('--tlo'),
  margin: { top: m, bottom: stopka ? '20mm' : m, left: m, right: m },
  displayHeaderFooter: stopka,
  headerTemplate: '<span></span>',
  footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#666">' +
    'strona <span class="pageNumber"></span> z <span class="totalPages"></span></div>',
  preferCSSPageSize: true,                                   // @page { size: … } w CSS wygrywa
});
console.log(`zapisano ${wynik} w ${Date.now() - t0} ms`);
await browser.close();

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `playwright` · danaco-id-1046 · plik `scripts/pdf-z-strony.mjs`
