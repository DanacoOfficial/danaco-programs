#!/usr/bin/env node
// Stabilne zrzuty stron do regresji wizualnej (wejście dla porownaj-katalogi.sh / reg-cli):
// stały czas (clock), wyłączone animacje i kursor, czekanie na fonty i sieć, ukrycie/zamaskowanie
// elementów zmiennych, kilka szerokości. Nazwy plików: <nazwa>-<szerokość>.png (stałe między przebiegami).
// Użycie: node zrzuty-stron.mjs KATALOG_WYJŚCIA URL[=nazwa] [URL…] [--szerokosci 375,1280]
//         [--ukryj '#data,#licznik'] [--maskuj '.reklama'] [--pelna] [--czas 2026-10-02T10:00:00+02:00]
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
const require = createRequire('/danaco-nexus/danaco-programs/kod/node/lib/node_modules/');
const { chromium } = require('playwright');

const arg = process.argv.slice(2);
const opcje = new Set(['--szerokosci', '--ukryj', '--maskuj', '--czas']);
const opt = (n, d) => (arg.includes(n) ? arg[arg.indexOf(n) + 1] : d);
const poz = arg.filter((a, i) => !a.startsWith('--') && !opcje.has(arg[i - 1]));
const [kat, ...adresy] = poz;
if (!kat || !adresy.length) { console.error('użycie: zrzuty-stron.mjs KATALOG URL[=nazwa]…'); process.exit(2); }
const szer = opt('--szerokosci', '375,1280').split(',').map(Number);
const ukryj = opt('--ukryj', ''); const maskuj = opt('--maskuj', '');
const czas = new Date(opt('--czas', '2026-10-02T10:00:00+02:00'));
mkdirSync(kat, { recursive: true });

const b = await chromium.launch();
for (const wpis of adresy) {
  const [url, nazwaJawna] = wpis.split('=');
  const nazwa = nazwaJawna || url.replace(/^https?:\/\/[^/]+\/?/, '').replace(/[^a-z0-9]+/gi, '_').replace(/^_|_$/g, '') || 'start';
  for (const w of szer) {
    const ctx = await b.newContext({ viewport: { width: w, height: 800 }, locale: 'pl-PL', timezoneId: 'Europe/Warsaw',
                                     reducedMotion: 'reduce', deviceScaleFactor: 1 });
    const p = await ctx.newPage();
    await p.clock.setFixedTime(czas);
    await p.goto(url, { waitUntil: 'networkidle' });
    await p.addStyleTag({ content: `*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}` +
                                   (ukryj ? `${ukryj}{visibility:hidden!important}` : '') });
    await p.evaluate(() => document.fonts.ready);
    const plik = join(kat, `${nazwa}-${w}.png`);
    await p.screenshot({ path: plik, fullPage: arg.includes('--pelna'), animations: 'disabled', caret: 'hide',
                         mask: maskuj ? maskuj.split(',').map((s) => p.locator(s)) : [] });
    console.log(plik);
    await ctx.close();
  }
}
await b.close();
