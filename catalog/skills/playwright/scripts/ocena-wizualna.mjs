#!/usr/bin/env node
// skill: playwright
// danaco-id: danaco-id-1046
// program: playwright
// plik: scripts/ocena-wizualna.mjs
// Maszynowa ocena wyniku wizualnego: zrzuty w 3 szerokościach, pomiary z DOM (kontrast WCAG, przepełnienia,
// obcięty tekst, rozmiary pisma, cele dotyku, obrazy), przejście klawiaturą (kolejność, widoczny fokus,
// elementy nieosiągalne) i porównanie z wzorcem programem odiff.
// Użycie:
//   node ocena-wizualna.mjs URL [--katalog WYNIKI] [--szerokosci 375,768,1280] [--silnik chromium|webkit|firefox]
//        [--ciemny] [--wzorzec KATALOG] [--prog-roznicy 0.5] [--zatwierdz] [--pelna] [--tab 60]
// Kod wyjścia: 0 brak błędów (ostrzeżenia możliwe), 1 są błędy, 2 błąd uruchomienia.
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync, existsSync, readdirSync, copyFileSync } from 'node:fs';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';

const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
const silnikiDir = process.env.PLAYWRIGHT_BROWSERS_PATH || '';
if (!existsSync(silnikiDir) || !readdirSync(silnikiDir).some((d) => d.startsWith('webkit-'))) {
  process.env.PLAYWRIGHT_BROWSERS_PATH = '/danaco-nexus/danaco-programs/web/playwright';
}
const pw = require('playwright');

const arg = process.argv.slice(2);
const zWartoscia = new Set(['--katalog', '--szerokosci', '--silnik', '--wzorzec', '--prog-roznicy', '--tab']);
const url = arg.find((a, i) => !a.startsWith('--') && !zWartoscia.has(arg[i - 1]));
const opt = (n, d) => (arg.includes(n) ? arg[arg.indexOf(n) + 1] : d);
if (!url) { console.error('podaj URL (http://… albo file://…)'); process.exit(2); }
const katalog = opt('--katalog', 'ocena');
const szerokosci = opt('--szerokosci', '375,768,1280').split(',').map(Number);
const silnik = opt('--silnik', 'chromium');
const wzorzec = opt('--wzorzec', '');
const progRoznicy = Number(opt('--prog-roznicy', '0.5'));
const maxTab = Number(opt('--tab', '60'));
mkdirSync(katalog, { recursive: true });

// Wykonywane w przeglądarce.
function pomiary() {
  const parse = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const mieszaj = (f, t) => ({ r: f.r * f.a + t.r * (1 - f.a), g: f.g * f.a + t.g * (1 - f.a), b: f.b * f.a + t.b * (1 - f.a), a: 1 });
  const lum = (c) => { const k = [c.r, c.g, c.b].map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
    return 0.2126 * k[0] + 0.7152 * k[1] + 0.0722 * k[2]; };
  const kontrast = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const opis = (el) => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
    (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : '');
  function tlo(el) {
    const warstwy = []; let niepewne = false;
    for (let e = el; e; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.backgroundImage !== 'none') niepewne = true;
      const c = parse(s.backgroundColor);
      if (c && c.a > 0) { warstwy.push(c); if (c.a >= 1) break; }
    }
    let t = { r: 255, g: 255, b: 255, a: 1 };
    for (const w of warstwy.reverse()) t = mieszaj(w, t);
    return { t, niepewne };
  }
  const widoczny = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 2 && r.height > 2 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0; };

  const bledy = [], ostrzezenia = [];
  const de = document.documentElement;
  if (de.scrollWidth > de.clientWidth + 1) {
    const winni = [...document.querySelectorAll('body *')].filter((e) => e.getBoundingClientRect().right > de.clientWidth + 1).slice(0, 3).map(opis);
    bledy.push(`poziomy overflow: ${de.scrollWidth} px > ${de.clientWidth} px (${winni.join(', ')})`);
  }
  const slabe = [], niepewne = []; const rozmiary = new Map();
  for (const el of document.querySelectorAll('body *')) {
    if (!widoczny(el)) continue;
    if (![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim().length > 0)) continue;
    const s = getComputedStyle(el);
    const px = parseFloat(s.fontSize), gruby = +s.fontWeight >= 700;
    rozmiary.set(Math.round(px), (rozmiary.get(Math.round(px)) || 0) + 1);
    const fg = parse(s.color); if (!fg) continue;
    const { t, niepewne: np } = tlo(el);
    if (np) { niepewne.push(opis(el)); continue; }
    const f = mieszaj({ ...fg, a: fg.a * (+s.opacity) }, t);
    const prog = (px >= 24 || (px >= 18.66 && gruby)) ? 3 : 4.5; const k = kontrast(f, t);
    if (k < prog) slabe.push(`${opis(el)} ${k.toFixed(2)}:1 < ${prog}`);
  }
  if (slabe.length) bledy.push(`kontrast poniżej progu WCAG AA (${slabe.length}): ${slabe.slice(0, 4).join('; ')}`);
  if (niepewne.length) ostrzezenia.push(`kontrast nieocenialny, tło z obrazu lub gradientu (${niepewne.length}): sprawdź wzrokiem`);
  const male = [...rozmiary.entries()].filter(([px]) => px < 12).reduce((a, [, n]) => a + n, 0);
  if (male) bledy.push(`tekst poniżej 12 px: ${male} elementów`);
  const rozne = [...rozmiary.keys()].sort((a, b) => a - b);
  if (rozne.length < 3) ostrzezenia.push(`hierarchia pisma uboga: ${rozne.length} rozmiary (${rozne.join(', ')} px)`);
  if (rozne.length > 14) ostrzezenia.push(`hierarchia pisma rozchwiana: ${rozne.length} rozmiarów (pismo płynne clamp() daje ich wiele, oceń wzrokiem)`);
  const h1 = document.querySelectorAll('h1').length;
  if (h1 !== 1) bledy.push(`liczba h1 = ${h1} (powinien być jeden)`);
  const obciete = [...document.querySelectorAll('body *')].filter((e) => widoczny(e) && e.children.length === 0 && e.textContent.trim() &&
    ['hidden', 'clip'].includes(getComputedStyle(e).overflowX) && e.scrollWidth > e.clientWidth + 1 &&
    getComputedStyle(e).textOverflow !== 'ellipsis').map(opis);
  if (obciete.length) bledy.push(`tekst obcięty bez wielokropka (${obciete.length}): ${obciete.slice(0, 3).join(', ')}`);
  const dlugie = [...document.querySelectorAll('p')].filter((p) => widoczny(p) && p.textContent.length > 120 &&
    p.getBoundingClientRect().width / (parseFloat(getComputedStyle(p).fontSize) * 0.5) > 90).length;
  if (dlugie) ostrzezenia.push(`akapity o wierszu dłuższym niż ok. 90 znaków: ${dlugie}`);
  const interaktywne = [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button],[tabindex]:not([tabindex="-1"])')].filter(widoczny);
  const male24 = interaktywne.filter((e) => { const r = e.getBoundingClientRect(); return r.width < 24 || r.height < 24; }).map(opis);
  if (male24.length) bledy.push(`cele dotyku poniżej 24 px (WCAG 2.5.8): ${male24.length} (${male24.slice(0, 3).join(', ')})`);
  const zepsute = [...document.images].filter((i) => i.complete && i.naturalWidth === 0).length;
  if (zepsute) bledy.push(`obrazy niezaładowane: ${zepsute}`);
  const bezAlt = [...document.images].filter((i) => !i.hasAttribute('alt')).length;
  if (bezAlt) bledy.push(`obrazy bez atrybutu alt: ${bezAlt}`);
  const bezNazwy = interaktywne.filter((e) => !(e.innerText || '').trim() && !e.getAttribute('aria-label') && !e.getAttribute('aria-labelledby') &&
    !e.getAttribute('title') && !(e.labels && e.labels.length) && !e.querySelector('img[alt]:not([alt=""])') && e.tagName !== 'INPUT' ).map(opis);
  if (bezNazwy.length) bledy.push(`elementy interaktywne bez nazwy dostępnej: ${bezNazwy.slice(0, 3).join(', ')}`);
  if (!document.documentElement.lang) bledy.push('brak atrybutu lang na html');
  return { bledy, ostrzezenia, rozmiary: rozne, interaktywne: interaktywne.length };
}

const stanFokusu = () => {
  const e = document.activeElement; if (!e || e === document.body) return null;
  const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
  const wskaznik = (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || (s.boxShadow && s.boxShadow !== 'none');
  const opis = e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/)[0] : '');
  return { opis, top: Math.round(r.top + scrollY), left: Math.round(r.left + scrollX), wskaznik: !!wskaznik };
};

const raport = [];
const przegladarka = await pw[silnik].launch();
const suma = { bledy: 0, ostrzezenia: 0 };
for (const w of szerokosci) {
  const ctx = await przegladarka.newContext({ viewport: { width: w, height: w < 800 ? 800 : 900 }, locale: 'pl-PL',
    hasTouch: w < 800, colorScheme: arg.includes('--ciemny') ? 'dark' : 'light', reducedMotion: 'reduce' });
  const page = await ctx.newPage();
  const konsola = [];
  page.on('pageerror', (e) => konsola.push('wyjątek JS: ' + String(e).slice(0, 120)));
  page.on('console', (m) => m.type() === 'error' && konsola.push('konsola: ' + m.text().slice(0, 120)));
  page.on('response', (r) => r.status() >= 400 && konsola.push(`HTTP ${r.status()}: ${r.url()}`));
  let wynik = { bledy: [], ostrzezenia: [], rozmiary: [], interaktywne: 0 };
  try {
    await page.goto(url, { waitUntil: 'networkidle', timeout: 30_000 });
    await page.evaluate(() => document.fonts && document.fonts.ready);
    wynik = await page.evaluate(pomiary);
  } catch (e) { wynik.bledy.push('nawigacja: ' + e.message.split('\n')[0]); }
  wynik.bledy.push(...konsola);
  const odwiedzone = []; let bezFokusu = 0;
  for (let i = 0; i < maxTab; i++) {
    await page.keyboard.press('Tab');
    const s = await page.evaluate(stanFokusu);
    if (!s) break;
    if (odwiedzone.some((o) => o.opis === s.opis && o.top === s.top && o.left === s.left)) break;
    odwiedzone.push(s); if (!s.wskaznik) bezFokusu++;
  }
  if (bezFokusu) wynik.bledy.push(`fokus klawiatury niewidoczny na ${bezFokusu} z ${odwiedzone.length} elementów`);
  const nieosiagniete = Math.max(0, wynik.interaktywne - odwiedzone.length);
  if (nieosiagniete > 0 && odwiedzone.length < maxTab) wynik.bledy.push(`nieosiągalne klawiaturą: ${nieosiagniete} elementów interaktywnych`);
  const skoki = odwiedzone.filter((o, i) => i && o.top < odwiedzone[i - 1].top - 40).length;
  if (skoki) wynik.ostrzezenia.push(`kolejność Tab cofa się w górę strony ${skoki} razy`);
  const nowy = join(katalog, `${silnik}-${w}.png`);
  await page.screenshot({ path: nowy, fullPage: arg.includes('--pelna') });
  let roznica = null;
  if (wzorzec) {
    const wz = join(wzorzec, `${silnik}-${w}.png`);
    if (arg.includes('--zatwierdz')) { mkdirSync(wzorzec, { recursive: true }); copyFileSync(nowy, wz); }
    else if (existsSync(wz)) {
      const o = spawnSync('odiff', ['--fail-on-layout', '--antialiasing', '--parsable-stdout', '-t', '0.1', wz, nowy, join(katalog, `roznica-${silnik}-${w}.png`)], { encoding: 'utf8' });
      roznica = o.status === 0 ? 0 : o.status === 21 ? 100 : Number((o.stdout || '').trim().split(';')[1]);
      if (roznica > progRoznicy) wynik.bledy.push(`różnica od wzorca ${roznica}% > ${progRoznicy}% (roznica-${silnik}-${w}.png)`);
    } else wynik.ostrzezenia.push('brak wzorca dla tej szerokości (użyj --zatwierdz po obejrzeniu zrzutu)');
  }
  suma.bledy += wynik.bledy.length; suma.ostrzezenia += wynik.ostrzezenia.length;
  raport.push({ silnik, szerokosc: w, plik: nowy, rozmiaryPisma: wynik.rozmiary, tab: odwiedzone.length, roznicaProc: roznica, bledy: wynik.bledy, ostrzezenia: wynik.ostrzezenia });
  await ctx.close();
}
await przegladarka.close();
writeFileSync(join(katalog, 'raport.json'), JSON.stringify({ url, raport }, null, 2));
for (const r of raport) {
  console.log(`${r.silnik} ${String(r.szerokosc).padStart(5)} px  tab=${r.tab}  pismo=${r.rozmiaryPisma.join('/')}px  błędy=${r.bledy.length}  ostrzeżenia=${r.ostrzezenia.length}`);
  for (const b of r.bledy) console.log('    BŁĄD  ' + b);
  for (const o of r.ostrzezenia) console.log('    uwaga ' + o);
}
console.log(`razem błędów: ${suma.bledy}; ostrzeżeń: ${suma.ostrzezenia}; zrzuty i raport.json w ${katalog}/`);
process.exit(suma.bledy ? 1 : 0);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `playwright` · danaco-id-1046 · plik `scripts/ocena-wizualna.mjs`
