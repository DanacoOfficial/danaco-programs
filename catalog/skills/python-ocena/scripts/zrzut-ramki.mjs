#!/usr/bin/env node
// skill: python-ocena
// danaco-id: danaco-id-0985
// program: python-ocena
// plik: scripts/zrzut-ramki.mjs
// Zrzut strony w jednej szerokości razem z ramkami elementów (nagłówek, przycisk główny, teksty) do oceny uwagi widza.
// Użycie: node zrzut-ramki.mjs ADRES WYNIK.png [--szer 1280] [--wys 800] [--pelna] [--cel SELEKTOR_CSS]
// --cel wskazuje element, który ma być celem uwagi zamiast pierwszego nagłówka (np. duża liczba, zdjęcie produktu).
// Obok WYNIK.png powstaje WYNIK.json: {"szer","wys","naglowek","cta","teksty":[[x,y,w,h],…],"pismo":[[px,znaki],…],"przepelnienie":px,"przyciski":[[tło,x,y,w,h],…]} w pikselach zrzutu.
import { createRequire } from 'node:module';
import { writeFileSync, existsSync, readdirSync } from 'node:fs';

const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
if (!existsSync(process.env.PLAYWRIGHT_BROWSERS_PATH || '') || !readdirSync(process.env.PLAYWRIGHT_BROWSERS_PATH).some((d) => d.startsWith('chromium'))) {
  process.env.PLAYWRIGHT_BROWSERS_PATH = '/danaco-nexus/danaco-programs/web/playwright';
}
const { chromium } = require('playwright');

const a = process.argv.slice(2);
const opcja = (n, d) => (a.includes(n) ? a[a.indexOf(n) + 1] : d);
const [adres, wynik] = a.filter((x, i) => !x.startsWith('--') && !['--szer', '--wys', '--cel'].includes(a[i - 1]));
if (!adres || !wynik) {
  console.error('Użycie: zrzut-ramki.mjs ADRES WYNIK.png [--szer 1280] [--wys 800] [--pelna] [--cel SELEKTOR_CSS]');
  process.exit(2);
}
const szer = Number(opcja('--szer', 1280));
const wys = Number(opcja('--wys', 800));
const pelna = a.includes('--pelna');
const cel = opcja('--cel', '');

function zmierz({ limitY, selektorCelu }) {
  const widoczny = (e) => {
    const r = e.getBoundingClientRect();
    const s = getComputedStyle(e);
    return r.width > 4 && r.height > 4 && s.visibility !== 'hidden' && s.display !== 'none' && Number(s.opacity) > 0.05 && r.top < limitY && r.bottom > 0;
  };
  const ramka = (e) => {
    const r = e.getBoundingClientRect();
    return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)];
  };
  const wPrzewijanym = (e) => {
    for (let r = e.parentElement; r && r !== document.body; r = r.parentElement) {
      if (['auto', 'scroll', 'hidden', 'clip'].includes(getComputedStyle(r).overflowX) && r.getBoundingClientRect().right <= window.innerWidth + 1) return false;
    }
    return true;
  };
  const naglowek = selektorCelu ? [...document.querySelectorAll(selektorCelu)].find(widoczny) : [...document.querySelectorAll('h1, h2')].find(widoczny);
  const przyciski = [...document.querySelectorAll('a, button, [role=button]')].filter(widoczny).filter((e) => {
    const t = getComputedStyle(e).backgroundColor;
    return t && t !== 'rgba(0, 0, 0, 0)' && t !== 'transparent';
  });
  const pole = (e) => { const r = e.getBoundingClientRect(); return r.width * r.height; };
  przyciski.sort((x, y) => pole(y) - pole(x));
  const pismo = [...document.querySelectorAll('h1,h2,h3,h4,p,li,a,button,label,span,td,th,div,small,b,strong,dd,dt')]
    .filter((e) => widoczny(e))
    .map((e) => [e, [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent.trim()).join(' ')])
    .filter(([, t]) => t.length > 0)
    .map(([e, t]) => [Math.round(parseFloat(getComputedStyle(e).fontSize) * 10) / 10, t.length]);
  const teksty = [...document.querySelectorAll('h1,h2,h3,p,li,a,button,label,span')]
    .filter((e) => widoczny(e) && [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim().length > 2))
    .map(ramka);
  return {
    naglowek: naglowek ? ramka(naglowek) : null,
    cta: przyciski.length ? ramka(przyciski[0]) : null,
    teksty,
    pismo,
    przepelnienie: Math.max(0, document.documentElement.scrollWidth - window.innerWidth,
      Math.round(Math.max(0, ...[...document.querySelectorAll('h1,h2,h3,p,a,button,img,li')].filter(widoczny).filter(wPrzewijanym).map((e) => e.getBoundingClientRect().right - window.innerWidth)))),
    przyciski: przyciski.map((e) => [getComputedStyle(e).backgroundColor, ...ramka(e)]),
  };
}

const przegladarka = await chromium.launch();
try {
  const strona = await przegladarka.newPage({ viewport: { width: szer, height: wys }, deviceScaleFactor: 1 });
  await strona.goto(adres, { waitUntil: 'networkidle', timeout: 30000 });
  await strona.evaluate(() => document.fonts && document.fonts.ready);
  const dane = await strona.evaluate(zmierz, { limitY: pelna ? 1e6 : wys, selektorCelu: cel });
  await strona.screenshot({ path: wynik, fullPage: pelna });
  writeFileSync(wynik.replace(/\.png$/, '.json'), JSON.stringify({ szer, wys, ...dane }));
  console.log(wynik);
} finally {
  await przegladarka.close();
}

// ---
//
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `python-ocena` · danaco-id-0985 · plik `scripts/zrzut-ramki.mjs`
