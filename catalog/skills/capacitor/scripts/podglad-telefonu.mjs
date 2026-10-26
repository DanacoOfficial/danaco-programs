#!/usr/bin/env node
// skill: capacitor
// danaco-id: danaco-id-1248
// program: capacitor
// plik: scripts/podglad-telefonu.mjs
// Podgląd aplikacji web w szerokości telefonu: zrzuty 3 urządzeń x tryb jasny i ciemny z symulowanymi obszarami
// bezpiecznymi (pasek stanu, pasek gestów), pomiar usterek i jeden arkusz PNG do obejrzenia.
// Użycie: node podglad-telefonu.mjs KATALOG_WEB [--wyniki katalog] [--strona index.html]
// Kod wyjścia: 0 bez usterek, 1 usterki, 2 błąd uruchomienia.
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join, extname, resolve } from 'node:path';

const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
process.env.PLAYWRIGHT_BROWSERS_PATH ||= '/danaco-nexus/danaco-programs/web/playwright';
const { chromium } = require('playwright');

const arg = process.argv.slice(2);
const opcja = (nazwa, domyslna) => (arg.includes(nazwa) ? arg[arg.indexOf(nazwa) + 1] : domyslna);
const katalogWeb = resolve(arg.find((a, i) => !a.startsWith('--') && !arg[i - 1]?.startsWith('--')) ?? '');
const wyniki = resolve(opcja('--wyniki', 'podglad'));
const strona = opcja('--strona', 'index.html');
if (!existsSync(join(katalogWeb, strona))) { console.error(`brak ${join(katalogWeb, strona)}`); process.exit(2); }

const urzadzenia = [
  { nazwa: 'maly-360x740', w: 360, h: 740, gora: 28, dol: 16 },
  { nazwa: 'sredni-390x844', w: 390, h: 844, gora: 47, dol: 24 },
  { nazwa: 'duzy-412x915', w: 412, h: 915, gora: 36, dol: 20 },
];
const typy = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };
const serwer = createServer(async (zad, odp) => {
  try {
    const sciezka = join(katalogWeb, decodeURIComponent(zad.url.split('?')[0]));
    if (!sciezka.startsWith(katalogWeb)) throw new Error('poza katalogiem');
    odp.writeHead(200, { 'content-type': typy[extname(sciezka)] ?? 'application/octet-stream' });
    odp.end(await readFile(sciezka));
  } catch { odp.writeHead(404); odp.end(); }
});
await new Promise((ok) => serwer.listen(0, '127.0.0.1', ok));
const adres = `http://127.0.0.1:${serwer.address().port}/${strona}`;
await mkdir(wyniki, { recursive: true });

const pomiar = () => {
  const luminancja = ([r, g, b]) => [r, g, b].map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; })
    .reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
  const kolor = (tekst) => (tekst.match(/[\d.]+/g) ?? []).map(Number);
  const tloElementu = (el) => {
    for (let e = el; e; e = e.parentElement) {
      const [r, g, b, a = 1] = kolor(getComputedStyle(e).backgroundColor);
      if (a > 0.5) return [r, g, b];
    }
    return [255, 255, 255];
  };
  const widoczny = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const usterki = [];
  const de = document.documentElement;
  if (de.scrollWidth > de.clientWidth + 1) usterki.push(`poziome przewijanie: ${de.scrollWidth} > ${de.clientWidth}`);
  const opis = (el) => el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : '');
  for (const el of document.querySelectorAll('a,button,input,select,textarea,[role=button]')) {
    if (!widoczny(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 48 || r.height < 48) usterki.push(`cel dotyku ${Math.round(r.width)}x${Math.round(r.height)} px (min 48): ${opis(el)} "${el.textContent.trim().slice(0, 24)}"`);
  }
  const widziane = new Set();
  for (const el of document.querySelectorAll('body *')) {
    if (!widoczny(el) || ![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
    const s = getComputedStyle(el);
    const rozmiar = parseFloat(s.fontSize);
    if (rozmiar < 12) usterki.push(`pismo ${rozmiar}px (min 12): ${opis(el)}`);
    const [r, g, b] = kolor(s.color);
    const tlo = tloElementu(el);
    const l1 = luminancja([r, g, b]); const l2 = luminancja(tlo);
    const kontrast = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    const duze = rozmiar >= 24 || (rozmiar >= 18.66 && Number(s.fontWeight) >= 700);
    const klucz = `${opis(el)}|${s.color}|${tlo}`;
    if (kontrast < (duze ? 3 : 4.5) && !widziane.has(klucz)) { widziane.add(klucz); usterki.push(`kontrast ${kontrast.toFixed(2)} (min ${duze ? 3 : 4.5}): ${opis(el)} "${el.textContent.trim().slice(0, 24)}"`); }
  }
  const gora = parseFloat(getComputedStyle(de).getPropertyValue('--safe-area-inset-top')) || 0;
  const dol = parseFloat(getComputedStyle(de).getPropertyValue('--safe-area-inset-bottom')) || 0;
  for (const el of document.querySelectorAll('h1,h2,p,button,nav')) {
    if (!widoczny(el)) continue;
    const r = el.getBoundingClientRect();
    const przypiety = getComputedStyle(el).position === 'fixed' || Boolean(el.closest('nav') && [...document.querySelectorAll('body *')].some((e) => e.contains(el) && getComputedStyle(e).position === 'fixed'));
    if (!przypiety && r.top >= 0 && r.top < gora - 1) usterki.push(`treść pod paskiem stanu (${Math.round(r.top)} < ${gora}): ${opis(el)}`);
    if (przypiety && el.tagName !== 'NAV' && r.bottom > window.innerHeight - dol + 1) usterki.push(`element interaktywny pod paskiem gestów: ${opis(el)}`);
  }
  const przypiete = [...document.querySelectorAll('body *')].filter((e) => widoczny(e) && getComputedStyle(e).position === 'fixed' && e.getBoundingClientRect().bottom >= window.innerHeight - 1);
  const wysokoscPaska = Math.max(0, ...przypiete.map((e) => e.getBoundingClientRect().height));
  const dopelnienie = parseFloat(getComputedStyle(document.body).paddingBottom) || 0;
  if (wysokoscPaska && dopelnienie < wysokoscPaska - 2) usterki.push(`dolny pasek zasłania koniec treści (padding ${dopelnienie} < ${wysokoscPaska})`);
  return usterki;
};

const przegladarka = await chromium.launch();
const raport = []; const zrzuty = [];
for (const u of urzadzenia) {
  for (const tryb of ['light', 'dark']) {
    const ctx = await przegladarka.newContext({ viewport: { width: u.w, height: u.h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, colorScheme: tryb, locale: 'pl-PL' });
    const page = await ctx.newPage();
    const bledy = [];
    page.on('console', (m) => m.type() === 'error' && bledy.push(`konsola: ${m.text().slice(0, 120)}`));
    page.on('pageerror', (e) => bledy.push(`wyjątek: ${String(e).slice(0, 120)}`));
    page.on('requestfailed', (r) => bledy.push(`żądanie nieudane: ${r.url()}`));
    await page.goto(adres, { waitUntil: 'networkidle' });
    await page.addStyleTag({ content: `:root{--safe-area-inset-top:${u.gora}px;--safe-area-inset-bottom:${u.dol}px}` });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(600);
    const usterki = [...bledy, ...(await page.evaluate(pomiar))];
    const plik = join(wyniki, `${u.nazwa}-${tryb === 'light' ? 'jasny' : 'ciemny'}.png`);
    await page.screenshot({ path: plik });
    zrzuty.push({ plik, podpis: `${u.nazwa} ${tryb === 'light' ? 'jasny' : 'ciemny'}`, w: u.w, h: u.h });
    raport.push({ nazwa: `${u.nazwa} ${tryb}`, usterki });
    await ctx.close();
  }
}

const komorki = await Promise.all(zrzuty.map(async (z) => `<figure><img src="data:image/png;base64,${(await readFile(z.plik)).toString('base64')}" style="width:${z.w}px"><figcaption>${z.podpis}</figcaption></figure>`));
const arkusz = await przegladarka.newPage({ viewport: { width: 2600, height: 900 } });
await arkusz.setContent(`<body style="margin:0;padding:16px;background:#888;font:12px sans-serif;display:grid;grid-template-columns:repeat(6,auto);gap:12px;align-items:start;justify-content:start"><style>figure{margin:0}figcaption{color:#fff;margin-top:4px}img{display:block;border-radius:10px}</style>${komorki.join('')}</body>`);
await arkusz.screenshot({ path: join(wyniki, 'arkusz.png'), fullPage: true });
await przegladarka.close();
serwer.close();

let razem = 0;
for (const r of raport) {
  console.log(`${r.nazwa}\t${r.usterki.length ? r.usterki.length + ' usterek' : 'czysto'}`);
  for (const u of r.usterki) console.log(`  - ${u}`);
  razem += r.usterki.length;
}
console.log(`OBEJRZYJ (Read): ${join(wyniki, 'arkusz.png')}`);
process.exit(razem ? 1 : 0);
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `capacitor` · danaco-id-1248 · plik `scripts/podglad-telefonu.mjs`
