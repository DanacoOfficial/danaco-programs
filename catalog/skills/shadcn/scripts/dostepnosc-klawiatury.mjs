#!/usr/bin/env node
// skill: shadcn
// danaco-id: danaco-id-1102
// program: shadcn
// plik: scripts/dostepnosc-klawiatury.mjs
// Sprawdza klawiaturą zachowanie okien, arkuszy, menu i list wyboru (Radix i Base UI): otwarcie
// klawiszem Enter, rola i nazwa dostępna, fokus w środku, uwięzienie fokusu w oknie modalnym,
// strzałki w menu i liście, zamknięcie klawiszem Escape i powrót fokusu do wyzwalacza.
// Użycie: node dostepnosc-klawiatury.mjs ADRES_BAZOWY PLIK_SCENARIUSZY.json [--szerokosc 1280]
// Plik: tablica scenariuszy albo obiekt z polem dostepnosc (wzorzec.json).
// Scenariusz: {nazwa, adres, otworz (selektor Playwright), rola, modalne?, strzalki? (rola elementu)}
// Kod wyjścia: 0 wszystko przeszło, 1 są błędy, 2 błąd uruchomienia.
import { createRequire } from 'node:module';
import { existsSync, readFileSync, readdirSync } from 'node:fs';

const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
const sciezkaSilnikow = process.env.PLAYWRIGHT_BROWSERS_PATH || '';
if (!existsSync(sciezkaSilnikow) || !readdirSync(sciezkaSilnikow).some((d) => d.startsWith('chromium'))) {
  process.env.PLAYWRIGHT_BROWSERS_PATH = '/danaco-nexus/danaco-programs/web/playwright';
}
const { chromium } = require('playwright');

const argumenty = process.argv.slice(2);
if (argumenty.length < 2) {
  console.error('Użycie: dostepnosc-klawiatury.mjs ADRES_BAZOWY PLIK_SCENARIUSZY.json [--szerokosc 1280]');
  process.exit(2);
}
const [adresBazowy, plikScenariuszy] = argumenty;
const szerokosc = argumenty.includes('--szerokosc') ? Number(argumenty[argumenty.indexOf('--szerokosc') + 1]) : 1280;
const wczytane = JSON.parse(readFileSync(plikScenariuszy, 'utf8'));
const scenariusze = Array.isArray(wczytane) ? wczytane : wczytane.dostepnosc || [];

const przegladarka = await chromium.launch();
let bledy = 0;
try {
  for (const sc of scenariusze) {
    const kontekst = await przegladarka.newContext({ viewport: { width: szerokosc, height: 800 }, locale: 'pl-PL' });
    const strona = await kontekst.newPage();
    const wyniki = [];
    const sprawdz = (warunek, opis) => {
      wyniki.push({ ok: Boolean(warunek), opis });
      if (!warunek) bledy += 1;
    };
    await strona.goto(new URL(sc.adres, adresBazowy).href, { waitUntil: 'networkidle' });
    const wyzwalacz = strona.locator(sc.otworz).filter({ visible: true }).first();
    await wyzwalacz.focus();
    await strona.keyboard.press('Enter');
    const tresc = strona.locator(`[role="${sc.rola}"]`).filter({ visible: true }).first();
    const otwarte = await tresc.waitFor({ state: 'visible', timeout: 3000 }).then(() => true, () => false);
    sprawdz(otwarte, `Enter na wyzwalaczu otwiera element z rolą ${sc.rola}`);
    if (otwarte) {
      await strona.waitForTimeout(400);
      const nazwa = await tresc.evaluate((el) => {
        const id = el.getAttribute('aria-labelledby');
        const zId = id ? id.split(' ').map((i) => document.getElementById(i)?.textContent?.trim() || '').join(' ').trim() : '';
        return el.getAttribute('aria-label') || zId;
      });
      if (['dialog', 'alertdialog'].includes(sc.rola)) {
        sprawdz(nazwa, `nazwa dostępna elementu (tytuł): „${nazwa || 'brak'}”`);
        const opis = await tresc.evaluate((el) => Boolean(el.getAttribute('aria-describedby') && document.getElementById(el.getAttribute('aria-describedby'))));
        sprawdz(opis, 'opis dostępny (aria-describedby wskazuje istniejący element)');
        const fokusWSrodku = await tresc.evaluate((el) => el.contains(document.activeElement));
        sprawdz(fokusWSrodku, 'fokus po otwarciu jest wewnątrz okna');
      }
      if (sc.modalne) {
        let uciekl = false;
        for (let i = 0; i < 14 && !uciekl; i += 1) {
          await strona.keyboard.press(i % 5 === 4 ? 'Shift+Tab' : 'Tab');
          uciekl = !(await tresc.evaluate((el) => el.contains(document.activeElement)));
        }
        sprawdz(!uciekl, 'Tab i Shift+Tab nie wyprowadzają fokusu poza okno modalne');
      }
      if (sc.strzalki) {
        await strona.keyboard.press('ArrowDown');
        const naElemencie = await strona.evaluate((rola) => {
          const a = document.activeElement;
          const aktywny = a?.getAttribute('aria-activedescendant');
          const cel = aktywny ? document.getElementById(aktywny) : a;
          return cel?.getAttribute('role') === rola || cel?.closest(`[role="${rola}"]`) !== null;
        }, sc.strzalki);
        sprawdz(naElemencie, `strzałka w dół ustawia fokus na elemencie o roli ${sc.strzalki}`);
      }
      await strona.keyboard.press('Escape');
      const zamkniete = await tresc.waitFor({ state: 'hidden', timeout: 3000 }).then(() => true, () => false);
      sprawdz(zamkniete, 'Escape zamyka element');
      await strona.waitForTimeout(300);
      const powrot = await wyzwalacz.evaluate((el) => el === document.activeElement || el.contains(document.activeElement));
      sprawdz(powrot, 'po zamknięciu fokus wraca do wyzwalacza');
    }
    console.log(`\n== ${sc.nazwa}`);
    for (const w of wyniki) console.log(`   ${w.ok ? 'OK    ' : 'BŁĄD  '}${w.opis}`);
    await kontekst.close();
  }
} catch (blad) {
  console.error(`Błąd uruchomienia kontroli: ${String(blad.message).split('\n')[0]}`);
  process.exitCode = 2;
} finally {
  await przegladarka.close();
}
if (process.exitCode === 2) process.exit(2);
console.log(`\nRazem błędów: ${bledy}`);
process.exit(bledy > 0 ? 1 : 0);

// ---
//
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `scripts/dostepnosc-klawiatury.mjs`
