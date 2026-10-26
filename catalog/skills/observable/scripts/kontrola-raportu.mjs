#!/usr/bin/env node
// skill: observable
// danaco-id: danaco-id-0156
// program: observable
// plik: scripts/kontrola-raportu.mjs
// Kontrola zbudowanego raportu (dist/): zrzut pełnej strony w 3 szerokościach dla każdej strony, błędy konsoli,
// zapytania do obcych hostów (czcionki, CDN), przewijanie poziome, najmniejsze pismo w wykresach SVG, brak lang,
// wykresy bez danych (pusty svg). Użycie: node kontrola-raportu.mjs DIST [WYNIKI=kontrola] [--strony index,rytm] [--szerokosci 375,768,1280]
// Kod wyjścia: 0 czysto, 1 są błędy, 2 błąd uruchomienia. Zrzuty obejrzyj narzędziem Read.
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, readdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { spawn } from 'node:child_process';

const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
process.env.PLAYWRIGHT_BROWSERS_PATH ||= '/danaco-nexus/danaco-programs/web/playwright';
const { chromium } = require('playwright');

const argumenty = process.argv.slice(2);
const opcja = (nazwa, domyslna) => { const i = argumenty.indexOf(nazwa); return i >= 0 ? argumenty.splice(i, 2)[1] : domyslna; };
const szerokosci = opcja('--szerokosci', '375,768,1280').split(',').map(Number);
const strony = opcja('--strony', '');
const [dist, wyniki = 'kontrola'] = argumenty;
if (!dist || !existsSync(join(dist, 'index.html'))) { console.error('podaj katalog dist z index.html'); process.exit(2); }
mkdirSync(wyniki, { recursive: true });

const listaStron = strony ? strony.split(',') : readdirSync(dist).filter((f) => f.endsWith('.html')).map((f) => f.slice(0, -5));
const port = 20000 + Math.floor(Math.random() * 20000);
const serwer = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1', '--directory', resolve(dist)], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 1000));

let bledy = 0;
const zglos = (tekst) => { bledy++; console.log('    BŁĄD  ' + tekst); };
const przegladarka = await chromium.launch();
try {
  for (const strona of listaStron) {
    for (const szer of szerokosci) {
      const kontekst = await przegladarka.newContext({ viewport: { width: szer, height: 900 } });
      const karta = await kontekst.newPage();
      const konsola = [], obce = [];
      karta.on('console', (m) => { if (m.type() === 'error') konsola.push(m.text()); });
      karta.on('pageerror', (e) => konsola.push(String(e)));
      karta.on('request', (r) => { const h = new URL(r.url()); if (h.hostname && h.hostname !== '127.0.0.1') obce.push(h.hostname); });
      await karta.goto(`http://127.0.0.1:${port}/${strona}.html`, { waitUntil: 'networkidle' });
      await karta.waitForTimeout(400);
      const pomiar = await karta.evaluate(() => {
        const pisma = [...document.querySelectorAll('main svg text')]
          .map((t) => parseFloat(getComputedStyle(t).fontSize)).filter(Number.isFinite);
        const wykresy = [...document.querySelectorAll('figure svg, svg.plot, [class^="plot"]')];
        const puste = wykresy.filter((s) => s.querySelectorAll('path,rect,circle,line').length < 3).length;
        const doc = document.documentElement;
        return { najmniejszePismo: pisma.length ? Math.min(...pisma) : null, wykresow: wykresy.length, puste,
                 przewijanie: doc.scrollWidth - doc.clientWidth, lang: doc.lang, tytul: document.title };
      });
      const plik = join(wyniki, `${strona}-${szer}.png`);
      await karta.screenshot({ path: plik, fullPage: true });
      console.log(`${strona} ${szer} px  wykresów=${pomiar.wykresow}  najmniejsze pismo wykresu=${pomiar.najmniejszePismo ?? 'brak'} px  zrzut=${plik}`);
      if (pomiar.przewijanie > 1) zglos(`przewijanie poziome strony: ${pomiar.przewijanie} px`);
      if (pomiar.najmniejszePismo !== null && pomiar.najmniejszePismo < 12) zglos(`pismo w wykresie poniżej 12 px (${pomiar.najmniejszePismo})`);
      if (pomiar.wykresow === 0) zglos('na stronie nie ma żadnego wykresu SVG');
      if (pomiar.puste) zglos(`wykresy bez znaczników: ${pomiar.puste}`);
      if (!pomiar.lang) zglos('brak atrybutu lang na html');
      if (konsola.length) zglos('błędy konsoli: ' + konsola.slice(0, 3).join(' | '));
      if (obce.length) zglos('zapytania do obcych hostów (prywatność, praca offline): ' + [...new Set(obce)].join(', '));
      await kontekst.close();
    }
  }
} finally {
  await przegladarka.close();
  serwer.kill();
}
writeFileSync(join(wyniki, 'podsumowanie.txt'), `błędów: ${bledy}\n`);
console.log(`razem błędów: ${bledy}`);
process.exit(bledy ? 1 : 0);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `observable` · danaco-id-0156 · plik `scripts/kontrola-raportu.mjs`
