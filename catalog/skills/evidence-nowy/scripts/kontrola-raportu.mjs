#!/usr/bin/env node
// skill: evidence-nowy
// danaco-id: danaco-id-0131
// program: evidence-nowy
// plik: scripts/kontrola-raportu.mjs
// Kontrola zbudowanego raportu Evidence (katalog build/): zrzut pełnej strony w kilku szerokościach, ramki błędów
// zapytań, tekst "NaN" i "undefined", angielskie separatory w liczbach, przewijanie poziome, pusty wykres (canvas
// bez treści), błędy konsoli, obce hosty (bez znanego extensions.duckdb.org z DuckDB-WASM), lang. Użycie: node kontrola-raportu.mjs BUILD [WYNIKI=kontrola]
//   [--strony index,formaty] [--szerokosci 375,1280]
// Kod wyjścia: 0 czysto, 1 są błędy, 2 błąd uruchomienia. Zrzuty obejrzyj narzędziem Read.
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { spawn } from 'node:child_process';

const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
process.env.PLAYWRIGHT_BROWSERS_PATH ||= '/danaco-nexus/danaco-programs/web/playwright';
const { chromium } = require('playwright');

const argumenty = process.argv.slice(2);
const opcja = (nazwa, domyslna) => { const i = argumenty.indexOf(nazwa); return i >= 0 ? argumenty.splice(i, 2)[1] : domyslna; };
const szerokosci = opcja('--szerokosci', '375,1280').split(',').map(Number);
const strony = opcja('--strony', '');
const [budowa, wyniki = 'kontrola'] = argumenty;
if (!budowa || !existsSync(join(budowa, 'index.html'))) { console.error('podaj katalog build z index.html'); process.exit(2); }
mkdirSync(wyniki, { recursive: true });

const znajdzStrony = (katalog, prefiks = '') => readdirSync(katalog).flatMap((nazwa) => {
  if (['_app', 'api', 'data', 'fonts'].includes(nazwa) && !prefiks) return [];
  const pelna = join(katalog, nazwa);
  if (statSync(pelna).isDirectory()) return znajdzStrony(pelna, `${prefiks}${nazwa}/`);
  return nazwa === 'index.html' ? [prefiks.replace(/\/$/, '')] : [];
});
const lista = strony ? strony.split(',').map((s) => (s === 'index' ? '' : s)) : znajdzStrony(budowa);
const port = 20000 + Math.floor(Math.random() * 20000);
const serwer = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1', '--directory', resolve(budowa)], { stdio: 'ignore' });
const pidSerwera = serwer.pid;
await new Promise((r) => setTimeout(r, 1000));

let bledy = 0;
const zglos = (tekst) => { bledy++; console.log('    BŁĄD  ' + tekst); };
const przegladarka = await chromium.launch();
try {
  for (const strona of lista) {
    for (const szer of szerokosci) {
      const kontekst = await przegladarka.newContext({ viewport: { width: szer, height: 900 } });
      const karta = await kontekst.newPage();
      const konsola = [], obce = [];
      karta.on('console', (m) => { if (m.type() === 'error') konsola.push(m.text()); });
      karta.on('pageerror', (e) => konsola.push(String(e)));
      karta.on('request', (r) => { const h = new URL(r.url()); if (h.hostname && h.hostname !== '127.0.0.1') obce.push(h.hostname); });
      await karta.goto(`http://127.0.0.1:${port}/${strona}${strona ? '/' : ''}`, { waitUntil: 'networkidle' });
      await karta.waitForTimeout(1200);
      const pomiar = await karta.evaluate(() => {
        const tekst = document.querySelector('main')?.innerText ?? document.body.innerText;
        const wykresy = [...document.querySelectorAll('main canvas')];
        const puste = wykresy.filter((c) => {
          const k = c.getContext('2d'); if (!k || !c.width || !c.height) return true;
          const d = k.getImageData(0, 0, c.width, c.height).data;
          for (let i = 3; i < d.length; i += 4 * 97) if (d[i] !== 0) return false;
          return true;
        }).length;
        const doc = document.documentElement;
        return {
          tekst, wykresow: wykresy.length, puste, przewijanie: doc.scrollWidth - doc.clientWidth,
          lang: doc.lang, tytul: document.title,
          ramkiBledow: [...document.querySelectorAll('main [class*="error" i], main pre')].map((e) => e.innerText.slice(0, 120)).filter(Boolean),
        };
      });
      const plik = join(wyniki, `${strona.replace(/\//g, '-') || 'index'}-${szer}.png`);
      await karta.screenshot({ path: plik, fullPage: true });
      console.log(`${strona || 'index'} ${szer} px  wykresów=${pomiar.wykresow}  zrzut=${plik}`);
      if (/Error in Query|Catalog Error|Binder Error|Parser Error|does not exist/i.test(pomiar.tekst)) zglos('komunikat błędu zapytania w treści strony');
      if (pomiar.ramkiBledow.length) zglos('ramka błędu: ' + pomiar.ramkiBledow[0]);
      if (/\bNaN\b|\bundefined\b|\bnull\b|\[object/.test(pomiar.tekst)) zglos('NaN, undefined albo null w treści');
      const angielskie = pomiar.tekst.match(/\b\d{1,3}(,\d{3})+(\.\d+)?\b/g);
      if (angielskie) zglos('angielski separator tysięcy w treści: ' + [...new Set(angielskie)].slice(0, 4).join(', '));
      if (pomiar.przewijanie > 1) zglos(`przewijanie poziome strony: ${pomiar.przewijanie} px`);
      if (pomiar.puste) zglos(`wykresy bez treści: ${pomiar.puste}`);
      if (!pomiar.lang) zglos('brak atrybutu lang na html');
      if (!/[ąćęłńóśźż]/i.test(pomiar.lang) && pomiar.lang && !pomiar.lang.startsWith('pl')) zglos(`lang=${pomiar.lang} zamiast pl`);
      if (konsola.length) zglos('błędy konsoli: ' + konsola.slice(0, 3).join(' | '));
      const znane = new Set(['extensions.duckdb.org']);
      const inne = [...new Set(obce)].filter((h) => !znane.has(h));
      if (inne.length) zglos('zapytania do obcych hostów: ' + inne.join(', '));
      await kontekst.close();
    }
  }
} finally {
  await przegladarka.close();
  process.kill(pidSerwera);
}
writeFileSync(join(wyniki, 'podsumowanie.txt'), `błędów: ${bledy}\n`);
console.log(`razem błędów: ${bledy}`);
process.exit(bledy ? 1 : 0);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `evidence-nowy` · danaco-id-0131 · plik `scripts/kontrola-raportu.mjs`
