#!/usr/bin/env node
// skill: shadcn
// danaco-id: danaco-id-1102
// program: shadcn
// plik: scripts/zrzuty-i-pomiar.mjs
// Kontrola wizualna aplikacji z komponentami shadcn/ui: zrzuty w kilku szerokościach, pomiary z DOM po
// renderowaniu i ostrzeżenia Radix z konsoli (brak tytułu lub opisu okna, błędne ARIA).
// Użycie:
//   node zrzuty-i-pomiar.mjs ADRES [--katalog WYNIKI] [--nazwa PRZEDROSTEK]
//        [--szerokosci 375,768,1280] [--ciemny] [--klasa-ciemna dark] [--pelna] [--bez-fokusu] [--sekcja]
//        [--akcje 'klik:SELEKTOR|wpisz:SELEKTOR::tekst|klawisz:Escape|czekaj:300']
// --akcje wykonuje kroki przed pomiarem (otwarcie okna, arkusza, menu); zrzut obejmuje wtedy widoczny
// ekran, bo nakładki Radix są ustalone względem okna (z --pelna cała strona).
// Kod wyjścia: 0 brak błędów, 1 znaleziono błędy, 2 błąd uruchomienia.
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync, existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
const sciezkaSilnikow = process.env.PLAYWRIGHT_BROWSERS_PATH || '';
if (!existsSync(sciezkaSilnikow) || !readdirSync(sciezkaSilnikow).some((d) => d.startsWith('chromium'))) {
  process.env.PLAYWRIGHT_BROWSERS_PATH = '/danaco-nexus/danaco-programs/web/playwright';
}
const { chromium } = require('playwright');

const argumenty = process.argv.slice(2);
const opcjeZWartoscia = new Set(['--katalog', '--nazwa', '--szerokosci', '--klasa-ciemna', '--akcje']);
const adres = argumenty.find((a, i) => !a.startsWith('--') && !opcjeZWartoscia.has(argumenty[i - 1]));
const opcja = (nazwa, domyslna) => (argumenty.includes(nazwa) ? argumenty[argumenty.indexOf(nazwa) + 1] : domyslna);
if (!adres) {
  console.error('Podaj adres strony (http://… albo file://…).');
  process.exit(2);
}
const katalog = opcja('--katalog', 'zrzuty');
const przedrostek = opcja('--nazwa', 'strona');
const szerokosci = opcja('--szerokosci', '375,768,1280').split(',').map(Number);
const ciemny = argumenty.includes('--ciemny');
const klasaCiemna = opcja('--klasa-ciemna', '');
const pelna = argumenty.includes('--pelna');
const sprawdzFokus = !argumenty.includes('--bez-fokusu');
const tylkoSekcja = argumenty.includes('--sekcja');
const akcje = opcja('--akcje', '').split('|').map((a) => a.trim()).filter(Boolean);
mkdirSync(katalog, { recursive: true });

// Wykonywane w przeglądarce: zwraca pomiary strony w bieżącej szerokości.
function zmierzStrone({ sprawdzFokusFlaga, pomijajH1 }) {
  const kanwa = document.createElement('canvas');
  kanwa.width = kanwa.height = 1;
  const ctx = kanwa.getContext('2d', { willReadFrequently: true });

  function naRgba(kolor) {
    const odczyt = (tlo) => {
      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = tlo;
      ctx.fillRect(0, 0, 1, 1);
      ctx.fillStyle = kolor;
      ctx.fillRect(0, 0, 1, 1);
      return ctx.getImageData(0, 0, 1, 1).data;
    };
    const naBialym = odczyt('#ffffff');
    const naCzarnym = odczyt('#000000');
    const alfa = 1 - (naBialym[0] - naCzarnym[0]) / 255;
    if (alfa <= 0.003) return [0, 0, 0, 0];
    return [naCzarnym[0] / alfa, naCzarnym[1] / alfa, naCzarnym[2] / alfa, alfa].map((v, i) => (i < 3 ? Math.round(Math.min(255, v)) : v));
  }
  const mieszaj = (gora, dol) => {
    const a = gora[3];
    return [0, 1, 2].map((i) => gora[i] * a + dol[i] * (1 - a)).concat([1]);
  };
  const luminancjaWcag = ([r, g, b]) => {
    const k = (v) => {
      const s = v / 255;
      return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
    };
    return 0.2126 * k(r) + 0.7152 * k(g) + 0.0722 * k(b);
  };
  const wspolczynnikWcag = (a, b) => {
    const l1 = luminancjaWcag(a);
    const l2 = luminancjaWcag(b);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  };
  const luminancjaApca = ([r, g, b]) => {
    const y = 0.2126729 * (r / 255) ** 2.4 + 0.7151522 * (g / 255) ** 2.4 + 0.072175 * (b / 255) ** 2.4;
    return y < 0.022 ? y + (0.022 - y) ** 1.414 : y;
  };
  const lcApca = (tekst, tlo) => {
    const yt = luminancjaApca(tekst);
    const yb = luminancjaApca(tlo);
    if (Math.abs(yb - yt) < 0.0005) return 0;
    if (yb > yt) {
      const s = (yb ** 0.56 - yt ** 0.57) * 1.14;
      return s < 0.1 ? 0 : (s - 0.027) * 100;
    }
    const s = (yb ** 0.65 - yt ** 0.62) * 1.14;
    return s > -0.1 ? 0 : (s + 0.027) * 100;
  };
  const wymaganeLc = (rozmiar, waga) => {
    if (rozmiar >= 36) return 45;
    if (rozmiar >= 24 && waga >= 700) return 45;
    if (rozmiar >= 24 || (rozmiar >= 16 && waga >= 700)) return 60;
    if (rozmiar < 12) return 90;
    return 75;
  };
  const opis = (el) => {
    const id = el.id ? `#${el.id}` : '';
    const klasa = typeof el.className === 'string' && el.className.trim() ? `.${el.className.trim().split(/\s+/)[0]}` : '';
    return `${el.tagName.toLowerCase()}${id}${klasa}`;
  };
  const widoczny = (el) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && Number(s.opacity) > 0;
  };

  function tloWynikowe(el) {
    const lancuch = [];
    for (let w = el; w; w = w.parentElement) lancuch.push(w);
    let zlozone = false;
    let wynik = [255, 255, 255, 1];
    for (const w of lancuch.reverse()) {
      const s = getComputedStyle(w);
      if (s.backgroundImage !== 'none') zlozone = true;
      const t = naRgba(s.backgroundColor);
      if (t[3] > 0) wynik = mieszaj(t, wynik);
    }
    return { rgb: wynik, zlozone };
  }

  const wPrzewijanym = (el) => {
    const bezwzgledny = getComputedStyle(el).position === 'absolute';
    for (let w = el.parentElement; w && w !== document.body; w = w.parentElement) {
      const ox = getComputedStyle(w).overflowX;
      if (ox !== 'auto' && ox !== 'scroll') continue;
      if (!bezwzgledny) return true;
      for (let r = el.offsetParent; r; r = r.parentElement) if (r === w) return true;
      return false;
    }
    return false;
  };
  const bledy = [];
  const ostrzezenia = [];
  const celeMale = new Map();
  const celeDotyku = new Map();
  const grupyApca = new Map();

  const dokument = document.documentElement;
  const przepelnienie = dokument.scrollWidth - dokument.clientWidth;
  if (przepelnienie > 0) {
    const winni = [...document.querySelectorAll('body *')]
      .filter((el) => el.getBoundingClientRect().right > dokument.clientWidth + 1 && widoczny(el) && !wPrzewijanym(el))
      .slice(0, 4)
      .map(opis);
    bledy.push(`poziome przewijanie: strona szersza o ${przepelnienie}px (${winni.join(', ')})`);
  }

  for (const el of document.body.querySelectorAll('*')) {
    const ukryte = getComputedStyle(el).overflowX;
    if ((ukryte === 'hidden' || ukryte === 'clip') && el.scrollWidth > el.clientWidth + 6 && el.clientWidth > 4 && getComputedStyle(el).textOverflow !== 'ellipsis' && widoczny(el)) {
      bledy.push(`treść przycięta przez overflow: ${opis(el)} (scrollWidth ${el.scrollWidth} > ${el.clientWidth})`);
    }
  }

  const naglowki = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(widoczny);
  const h1 = naglowki.filter((h) => h.tagName === 'H1').length;
  if (!pomijajH1 && h1 !== 1) bledy.push(`nagłówków h1: ${h1} (powinien być dokładnie jeden)`);
  let poprzedni = 0;
  for (const h of naglowki) {
    const poziom = Number(h.tagName[1]);
    if (poprzedni && poziom > poprzedni + 1) ostrzezenia.push(`nagłówek ${h.tagName.toLowerCase()} po h${poprzedni}: pominięty poziom`);
    poprzedni = poziom;
  }
  if (!document.documentElement.lang) bledy.push('brak atrybutu lang na <html>');
  const glowne = document.querySelectorAll('main, [role="main"]').length;
  if (glowne > 1) bledy.push(`${glowne} landmarków main (SidebarInset jest już elementem main)`);
  if (/^en/i.test(document.documentElement.lang) && /[ąćęłńóśźż]/i.test(document.body.innerText)) bledy.push('lang="en" przy polskiej treści: init tworzy index.html z lang="en", ustaw lang="pl"');
  if (/^(vite-app|vite \+ react|)$/i.test(document.title.trim())) ostrzezenia.push(`domyślny tytuł strony „${document.title}”`);

  const rozmiary = new Map();
  const kontrast = [];
  const dlugosci = [];
  const przejscie = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const zbadane = new Set();
  for (let wezel = przejscie.nextNode(); wezel; wezel = przejscie.nextNode()) {
    if (!wezel.textContent.trim()) continue;
    const el = wezel.parentElement;
    if (!el || zbadane.has(el) || !widoczny(el) || el.closest('svg, script, style, [aria-hidden="true"]')) continue;
    zbadane.add(el);
    const s = getComputedStyle(el);
    const rozmiar = parseFloat(s.fontSize);
    const waga = Number(s.fontWeight);
    rozmiary.set(rozmiar, (rozmiary.get(rozmiar) || 0) + 1);
    if (rozmiar < 12) ostrzezenia.push(`tekst ${rozmiar}px poniżej 12px: ${opis(el)}`);

    const tlo = tloWynikowe(el);
    const kolorTekstu = naRgba(s.color);
    const tekst = mieszaj(kolorTekstu, tlo.rgb);
    const wcag = wspolczynnikWcag(tekst, tlo.rgb);
    const lc = Math.abs(lcApca(tekst, tlo.rgb));
    const duzy = rozmiar >= 24 || (rozmiar >= 18.66 && waga >= 700);
    const prog = duzy ? 3 : 4.5;
    const wymagane = wymaganeLc(rozmiar, waga);
    const wpis = {
      element: opis(el), tekst: wezel.textContent.trim().slice(0, 40), rozmiar, waga,
      wcag: Number(wcag.toFixed(2)), lc: Number(lc.toFixed(1)), wymaganeLc: wymagane, tloZlozone: tlo.zlozone,
    };
    let pokrytyObrazem = false;
    if (!tlo.zlozone && (wcag < prog || lc < wymagane)) {
      el.scrollIntoView({ block: 'center', inline: 'nearest' });
      const r = el.getBoundingClientRect();
      const stos = document.elementsFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      pokrytyObrazem = stos.some((s2) => s2 !== el && !s2.contains(el) && !el.contains(s2) &&
        (['IMG', 'VIDEO', 'CANVAS', 'PICTURE'].includes(s2.tagName) || getComputedStyle(s2).backgroundImage !== 'none'));
    }
    if (tlo.zlozone || pokrytyObrazem) {
      ostrzezenia.push(`tło złożone (obraz lub gradient), kontrast sprawdź wzrokiem: ${wpis.element} „${wpis.tekst}”`);
    } else {
      if (wcag < prog) bledy.push(`kontrast WCAG ${wpis.wcag}:1 < ${prog}:1: ${wpis.element} „${wpis.tekst}” (${rozmiar}px/${waga})`);
      else if (lc < wymagane) {
        const klucz = `${wpis.element}|${rozmiar}|${waga}|${wpis.lc}`;
        const grupa = grupyApca.get(klucz) || { ile: 0, wpis };
        grupa.ile += 1;
        grupyApca.set(klucz, grupa);
      }
    }
    kontrast.push(wpis);

    if (el.tagName === 'P' && rozmiar >= 14) {
      const sredniaSzerokosc = (() => {
        ctx.font = `${s.fontStyle} ${s.fontWeight} ${s.fontSize} ${s.fontFamily}`;
        return ctx.measureText('abcdefghijklmnoprstuwyząćęłńóśźż ').width / 33;
      })();
      const znaki = Math.round(el.getBoundingClientRect().width / sredniaSzerokosc);
      if (el.textContent.trim().length > 90) dlugosci.push({ element: opis(el), znakiWWierszu: znaki });
      if (el.textContent.trim().length > 140 && znaki > 85) ostrzezenia.push(`wiersz akapitu ok. ${znaki} znaków (>85): ${opis(el)}`);
    }
  }

  const interaktywne = [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button]')].filter(widoczny);
  for (const el of interaktywne) {
    const cel = el.tagName === 'INPUT' ? el.closest('label') : null;
    let r = (cel || el).getBoundingClientRect();
    // Pole kliknięcia powiększone elementem ::after (tak robi Checkbox shadcn: after:-inset-x-3 after:-inset-y-2).
    const po = getComputedStyle(el, '::after');
    if (po.position === 'absolute' && po.content !== 'none') {
      const szer = parseFloat(po.width);
      const wys = parseFloat(po.height);
      if (szer >= r.width && wys >= r.height) r = { width: szer, height: wys };
    }
    const wTekscie = el.tagName === 'A' && getComputedStyle(el).display === 'inline' && el.closest('p,li,dd,label');
    if (wTekscie) continue;
    if (r.width < 24 || r.height < 24) {
      const klucz = `${Math.round(r.width)}×${Math.round(r.height)}px: ${opis(el)}`;
      celeMale.set(klucz, (celeMale.get(klucz) || 0) + 1);
    }
    else if (window.innerWidth <= 640 && (r.height < 40 || r.width < 40) && el.tagName !== 'A') {
      const klucz = `${Math.round(r.width)}×${Math.round(r.height)}px: ${opis(el)}`;
      celeDotyku.set(klucz, (celeDotyku.get(klucz) || 0) + 1);
    }
    if (window.innerWidth <= 640 && el.tagName === 'INPUT' && ['text', 'email', 'tel', 'search', 'url', 'number', 'password'].includes(el.type) && parseFloat(getComputedStyle(el).fontSize) < 16) {
      ostrzezenia.push(`pole ${opis(el)} ma ${getComputedStyle(el).fontSize} (< 16px): iOS przybliża stronę po wejściu w pole`);
    }
    const nazwa = el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || el.textContent.trim() ||
      el.getAttribute('title') || (el.id && document.querySelector(`label[for="${el.id}"]`)) || el.closest('label');
    if (!nazwa) bledy.push(`element interaktywny bez nazwy dostępnej: ${opis(el)}`);
  }

  for (const obraz of document.images) {
    if (!obraz.hasAttribute('alt')) bledy.push(`obraz bez atrybutu alt: ${obraz.getAttribute('src')}`);
    if (!obraz.getAttribute('width') || !obraz.getAttribute('height')) ostrzezenia.push(`obraz bez width i height (przeskok układu): ${obraz.getAttribute('src')}`);
  }

  for (const { ile, wpis } of grupyApca.values()) {
    ostrzezenia.push(`kontrast APCA Lc ${wpis.lc} < ${wpis.wymaganeLc} (${wpis.rozmiar}px/${wpis.waga}, ×${ile}): ${wpis.element} „${wpis.tekst}”`);
  }

  for (const [klucz, ile] of celeMale) bledy.push(`cel dotyku < 24px (×${ile}) ${klucz}`);
  for (const [klucz, ile] of celeDotyku) ostrzezenia.push(`cel dotyku < 40px na telefonie (×${ile}) ${klucz}`);

  const rozmiaryPosortowane = [...rozmiary.keys()].sort((a, b) => a - b);
  if (rozmiaryPosortowane.length > 14) ostrzezenia.push(`${rozmiaryPosortowane.length} różnych rozmiarów tekstu (>14): skala bez dyscypliny`);

  const odstepyPozaSiatka = new Map();
  for (const el of document.body.querySelectorAll('*')) {
    if (!widoczny(el)) continue;
    const s = getComputedStyle(el);
    for (const wlasciwosc of ['paddingTop', 'paddingBottom', 'paddingLeft', 'paddingRight', 'marginTop', 'marginBottom', 'rowGap', 'columnGap']) {
      const v = parseFloat(s[wlasciwosc]);
      if (v > 0 && v < 400 && Math.abs(v - Math.round(v / 2) * 2) > 0.51) odstepyPozaSiatka.set(v, (odstepyPozaSiatka.get(v) || 0) + 1);
    }
  }
  const poza = [...odstepyPozaSiatka.entries()].sort((a, b) => b[1] - a[1]).slice(0, 6);

  return {
    bledy, ostrzezenia: [...new Set(ostrzezenia)],
    rozmiaryTekstu: rozmiaryPosortowane,
    najslabszyKontrast: kontrast.filter((k) => !k.tloZlozone).sort((a, b) => a.wcag - b.wcag).slice(0, 5),
    dlugosciWierszy: dlugosci.slice(0, 6),
    odstepyPozaSiatka: poza.map(([px, ile]) => `${px}px ×${ile}`),
    wysokoscStrony: dokument.scrollHeight,
    sprawdzFokusFlaga,
  };
}

const przegladarka = await chromium.launch();
const raport = { adres, ciemny, szerokosci: {} };
let liczbaBledow = 0;
try {
  for (const szerokosc of szerokosci) {
    const kontekst = await przegladarka.newContext({
      viewport: { width: szerokosc, height: Math.round(szerokosc < 800 ? 812 : 800) },
      locale: 'pl-PL', colorScheme: ciemny ? 'dark' : 'light', hasTouch: szerokosc < 800, deviceScaleFactor: 1,
    });
    const strona = await kontekst.newPage();
    const bledyStrony = [];
    strona.on('pageerror', (e) => bledyStrony.push(`wyjątek JS: ${String(e).slice(0, 140)}`));
    strona.on('console', (m) => {
      if (m.type() === 'error') bledyStrony.push(`konsola: ${m.text().slice(0, 160)}`);
      else if (m.type() === 'warning' && /Description|DialogTitle|SheetTitle|aria-|accessible|Missing/i.test(m.text())) bledyStrony.push(`ostrzeżenie Radix: ${m.text().slice(0, 160)}`);
    });
    strona.on('response', (r) => r.status() >= 400 && bledyStrony.push(`HTTP ${r.status()}: ${r.url()}`));
    await strona.goto(adres, { waitUntil: 'networkidle', timeout: 30_000 });
    if (ciemny && klasaCiemna) await strona.evaluate((k) => document.documentElement.classList.add(k), klasaCiemna);
    await strona.evaluate(() => document.fonts.ready);
    await strona.waitForTimeout(250);
    for (const akcja of akcje) {
      const [rodzaj, ...reszta] = akcja.split(':');
      const argument = reszta.join(':');
      if (rodzaj === 'klik') await strona.locator(argument).filter({ visible: true }).first().click({ timeout: 5000 });
      else if (rodzaj === 'wpisz') { const [sel, ...tekst] = argument.split('::'); await strona.locator(sel).filter({ visible: true }).first().fill(tekst.join('::')); }
      else if (rodzaj === 'klawisz') await strona.keyboard.press(argument);
      else if (rodzaj === 'czekaj') await strona.waitForTimeout(Number(argument));
      else throw new Error(`Nieznana akcja: ${akcja}`);
      await strona.waitForTimeout(450);
    }

    const wynik = await strona.evaluate(zmierzStrone, { sprawdzFokusFlaga: sprawdzFokus, pomijajH1: tylkoSekcja });
    wynik.bledy.push(...bledyStrony);

    if (sprawdzFokus) {
      const bezFokusu = [];
      await strona.evaluate(() => window.scrollTo(0, 0));
      for (let i = 0; i < 40; i += 1) {
        await strona.keyboard.press('Tab');
        const stan = await strona.evaluate(() => {
          const el = document.activeElement;
          if (!el || el === document.body) return null;
          const s = getComputedStyle(el);
          const obrys = s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0;
          const cien = s.boxShadow !== 'none';
          return { opis: `${el.tagName.toLowerCase()}${el.id ? '#' + el.id : ''} „${(el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 24)}”`, widoczny: obrys || cien };
        });
        if (!stan) break;
        if (!stan.widoczny) bezFokusu.push(stan.opis);
      }
      if (bezFokusu.length) wynik.bledy.push(`brak widocznego fokusu klawiatury: ${[...new Set(bezFokusu)].slice(0, 4).join(', ')}`);
    }

    await strona.emulateMedia({ reducedMotion: 'reduce', colorScheme: ciemny ? 'dark' : 'light' });
    const ruch = await strona.evaluate(() => document.getAnimations().filter((a) => a.playState === 'running' && a.effect?.getComputedTiming().iterations === Infinity).length);
    if (ruch > 0) wynik.bledy.push(`${ruch} animacji nieskończonych działa mimo prefers-reduced-motion: reduce`);
    await strona.emulateMedia({ reducedMotion: 'no-preference', colorScheme: ciemny ? 'dark' : 'light' });

    if (!akcje.length) {
      await strona.evaluate(() => {
        window.scrollTo(0, 0);
        document.querySelectorAll('*').forEach((el) => { if (el.scrollLeft) el.scrollLeft = 0; });
        document.activeElement?.blur();
      });
    }
    const plik = join(katalog, `${przedrostek}-${szerokosc}${ciemny ? '-ciemny' : ''}.png`);
    await strona.screenshot({ path: plik, fullPage: pelna || !akcje.length });
    wynik.zrzut = plik;
    raport.szerokosci[szerokosc] = wynik;
    liczbaBledow += wynik.bledy.length;

    console.log(`\n== ${szerokosc}px  zrzut: ${plik}  wysokość strony: ${wynik.wysokoscStrony}px`);
    console.log(`   rozmiary tekstu (px): ${wynik.rozmiaryTekstu.join(', ')}`);
    if (wynik.najslabszyKontrast.length) {
      const n = wynik.najslabszyKontrast[0];
      console.log(`   najsłabszy kontrast: ${n.wcag}:1, Lc ${n.lc} – ${n.element} „${n.tekst}”`);
    }
    if (wynik.odstepyPozaSiatka.length) console.log(`   odstępy poza siatką 2px: ${wynik.odstepyPozaSiatka.join(', ')}`);
    for (const b of wynik.bledy) console.log(`   BŁĄD: ${b}`);
    for (const o of wynik.ostrzezenia) console.log(`   ostrzeżenie: ${o}`);
    await kontekst.close();
  }
} catch (blad) {
  console.error(`Błąd uruchomienia pomiaru: ${String(blad.message).split('\n')[0]}`);
  process.exitCode = 2;
} finally {
  await przegladarka.close();
}
if (process.exitCode === 2) process.exit(2);
writeFileSync(join(katalog, `${przedrostek}-raport.json`), JSON.stringify(raport, null, 2));
console.log(`\nRazem błędów: ${liczbaBledow}`);
process.exit(liczbaBledow > 0 ? 1 : 0);

// ---
//
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `scripts/zrzuty-i-pomiar.mjs`
