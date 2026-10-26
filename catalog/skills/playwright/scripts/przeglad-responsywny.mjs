#!/usr/bin/env node
// skill: playwright
// danaco-id: danaco-id-1046
// program: playwright
// plik: scripts/przeglad-responsywny.mjs
// Przegląd responsywności strony: zrzuty w kilku szerokościach i silnikach + automatyczne
// wykrywanie typowych usterek: poziomy pasek przewijania (overflow), błędy konsoli/JS,
// nieudane żądania, odpowiedzi HTTP >= 400, obrazy bez wymiarów (CLS), małe cele dotyku.
// Użycie:
//   node przeglad-responsywny.mjs URL [--katalog WYNIKI] [--szerokosci 360,768,1280]
//        [--przegladarki chromium,firefox,webkit] [--pelna]
// Kod wyjścia: 0 = bez usterek, 1 = znaleziono usterki, 2 = błąd uruchomienia.
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync, existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
if (!existsSync(process.env.PLAYWRIGHT_BROWSERS_PATH || '/nie') ||
    !readdirSync(process.env.PLAYWRIGHT_BROWSERS_PATH).some((d) => d.startsWith('firefox-'))) {
  process.env.PLAYWRIGHT_BROWSERS_PATH = '/danaco-nexus/danaco-programs/web/playwright'; // pełny zestaw silników
}
const pw = require('playwright');

const arg = process.argv.slice(2);
const zOpcja = new Set(['--katalog', '--szerokosci', '--przegladarki']);
const url = arg.find((a, i) => !a.startsWith('--') && !zOpcja.has(arg[i - 1]));
const opt = (n, d) => (arg.includes(n) ? arg[arg.indexOf(n) + 1] : d);
if (!url) { console.error('podaj URL'); process.exit(2); }
const katalog = opt('--katalog', 'przeglad');
const szer = opt('--szerokosci', '360,768,1280').split(',').map(Number);
const silniki = opt('--przegladarki', 'chromium,webkit').split(',');
const pelna = arg.includes('--pelna');
mkdirSync(katalog, { recursive: true });

const raport = [];
for (const nazwa of silniki) {
  const browser = await pw[nazwa].launch();
  for (const w of szer) {
    const ctx = await browser.newContext({ viewport: { width: w, height: Math.round(w * 1.6 > 900 ? 900 : w * 1.9) },
      locale: 'pl-PL', hasTouch: w < 800, isMobile: nazwa === 'chromium' && w < 800 });
    const page = await ctx.newPage();
    const usterki = [];
    page.on('console', (m) => m.type() === 'error' && usterki.push('konsola: ' + m.text().slice(0, 140)));
    page.on('pageerror', (e) => usterki.push('wyjątek JS: ' + String(e).slice(0, 140)));
    page.on('requestfailed', (r) => usterki.push('żądanie nieudane: ' + r.url()));
    page.on('response', (r) => r.status() >= 400 && usterki.push(`HTTP ${r.status()}: ${r.url()}`));
    const t0 = Date.now();
    try {
      await page.goto(url, { waitUntil: 'networkidle', timeout: 30_000 });
    } catch (e) { usterki.push('nawigacja: ' + e.message.split('\n')[0]); }
    const m = await page.evaluate(() => {
      const de = document.documentElement;
      const szerokie = [...document.querySelectorAll('body *')]
        .filter((el) => el.getBoundingClientRect().right > de.clientWidth + 1)
        .slice(0, 3).map((el) => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
          (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : ''));
      const obrazyBezWymiarow = [...document.images].filter((i) => !i.getAttribute('width') || !i.getAttribute('height')).length;
      const maleCele = [...document.querySelectorAll('a,button,input,select,textarea,[role=button]')]
        .filter((el) => { const r = el.getBoundingClientRect(); return r.width > 0 && (r.width < 24 || r.height < 24); }).length;
      return { scrollWidth: de.scrollWidth, clientWidth: de.clientWidth, szerokie, obrazyBezWymiarow,
        maleCele, tekst: document.body ? document.body.innerText.trim().length : 0 };
    }).catch(() => ({}));
    if (m.scrollWidth > m.clientWidth + 1) usterki.push(`poziomy overflow: ${m.scrollWidth}px > ${m.clientWidth}px (${m.szerokie.join(', ')})`);
    if (m.tekst === 0) usterki.push('pusta strona (brak tekstu w body)');
    if (m.obrazyBezWymiarow) usterki.push(`obrazy bez width/height: ${m.obrazyBezWymiarow} (ryzyko CLS)`);
    if (w < 800 && m.maleCele) usterki.push(`cele dotyku < 24 px: ${m.maleCele} (WCAG 2.5.8)`);
    const plik = join(katalog, `${nazwa}-${w}.png`);
    await page.screenshot({ path: plik, fullPage: pelna });
    raport.push({ silnik: nazwa, szerokosc: w, czas_ms: Date.now() - t0, plik, usterki });
    await ctx.close();
  }
  await browser.close();
}
writeFileSync(join(katalog, 'raport.json'), JSON.stringify({ url, raport }, null, 2));
let suma = 0;
for (const r of raport) {
  suma += r.usterki.length;
  console.log(`${r.silnik.padEnd(8)} ${String(r.szerokosc).padStart(5)} px  ${String(r.czas_ms).padStart(5)} ms  usterki: ${r.usterki.length}`);
  for (const u of r.usterki) console.log('    - ' + u);
}
console.log(`razem usterek: ${suma}; zrzuty i raport.json w ${katalog}/`);
process.exit(suma ? 1 : 0);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `playwright` · danaco-id-1046 · plik `scripts/przeglad-responsywny.mjs`
