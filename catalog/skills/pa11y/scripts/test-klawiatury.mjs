#!/usr/bin/env node
// skill: pa11y
// danaco-id: danaco-id-1042
// program: pa11y
// plik: scripts/test-klawiatury.mjs
// Test obsługi klawiaturą (czego pa11y/axe nie sprawdzają): przechodzi Tab-em po stronie i raportuje
//  - kolejność fokusu (rola, nazwa, pozycja),
//  - fokus niewidoczny (styl elementu z fokusem nie różni się od stanu bez fokusu: outline, box-shadow, tło, ramka),
//  - pułapkę fokusu (ten sam element kilka razy z rzędu / cykl przed końcem strony),
//  - elementy klikalne nieosiągalne klawiaturą (onclick / role=button / cursor:pointer bez tabindex),
//  - skok fokusu „wstecz” na ekranie (kolejność niezgodna z układem: top/left maleje o > 40 px).
//  - z --klik SEL [--kontener SEL]: stan po kliknięciu (okno modalne, menu) – fokus ma trafić do kontenera i w nim zostać.
// Użycie: node test-klawiatury.mjs URL [--maks 60] [--telefon] [--klik SEL] [--kontener SEL]   Kod: 0 brak problemów, 1 są.
import { createRequire } from 'node:module';
const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
const { chromium } = require('playwright');

const a = process.argv.slice(2);
const url = a[0];
const maks = Number(a.includes('--maks') ? a[a.indexOf('--maks') + 1] : 60);
if (!url) { console.error('użycie: test-klawiatury.mjs URL [--maks 60] [--telefon]'); process.exit(2); }
const b = await chromium.launch();
const p = await b.newPage(a.includes('--telefon') ? { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }
                                                  : { viewport: { width: 1280, height: 900 } });
await p.goto(url, { waitUntil: 'load' });
const opt = (n) => (a.includes(n) ? a[a.indexOf(n) + 1] : null);
const klik = opt('--klik'), kontener = opt('--kontener');
if (klik) { await p.focus(klik); await p.keyboard.press('Enter'); await p.waitForTimeout(300); }
const problemy = [];
const kolejnosc = [];

// elementy klikalne nieosiągalne klawiaturą
const nieosiagalne = await p.evaluate(() => [...document.querySelectorAll('body *')].filter((el) => {
  const klik = el.hasAttribute('onclick') || el.getAttribute('role') === 'button' || getComputedStyle(el).cursor === 'pointer';
  const natywny = el.matches('a[href],button,input,select,textarea,summary,[contenteditable=""],[contenteditable=true]');
  return klik && !natywny && el.tabIndex < 0 && !el.closest('a[href],button,label');
}).map((el) => `${el.tagName.toLowerCase()}${el.className ? '.' + String(el.className).split(' ')[0] : ''} „${(el.innerText || '').trim().slice(0, 30)}”`));
for (const n of nieosiagalne) problemy.push(`klikalny, ale nieosiągalny klawiaturą (2.1.1): ${n}`);

const opis = () => p.evaluate(() => {
  const el = document.activeElement;
  if (!el || el === document.body) return null;
  const r = el.getBoundingClientRect();
  const s = getComputedStyle(el);
  const styl = [s.outlineStyle, s.outlineWidth, s.outlineColor, s.boxShadow, s.backgroundColor, s.borderColor, s.textDecorationLine].join('|');
  // przybliżona nazwa dostępna: aria-label → aria-labelledby → <label> → alt obrazu w środku → tekst → title
  const lb = el.getAttribute('aria-labelledby');
  const formularz = el.matches('input,select,textarea');
  const nazwa = (el.getAttribute('aria-label') || (lb && document.getElementById(lb)?.innerText) ||
                 (el.labels && el.labels[0]?.innerText) || el.getAttribute('alt') ||
                 el.querySelector?.('img[alt]:not([alt=""])')?.getAttribute('alt') ||
                 (!formularz ? el.innerText : '') || (el.matches('input[type=submit],input[type=button]') ? el.value : '') ||
                 el.getAttribute('title') || '').trim().replace(/\s+/g, ' ').slice(0, 40);
  el.setAttribute('data-kb-id', el.getAttribute('data-kb-id') || Math.random().toString(36).slice(2, 8));
  return { id: el.getAttribute('data-kb-id'), tag: el.tagName.toLowerCase(), nazwa, styl,
           top: Math.round(r.top + scrollY), left: Math.round(r.left + scrollX) };
});
const stylBezFokusu = (id) => p.evaluate((id) => {
  const el = document.querySelector(`[data-kb-id="${id}"]`); el.blur();
  const s = getComputedStyle(el);
  return [s.outlineStyle, s.outlineWidth, s.outlineColor, s.boxShadow, s.backgroundColor, s.borderColor, s.textDecorationLine].join('|');
}, id);

let poprzedni = null;
const widziane = new Map();
for (let i = 0; i < maks; i++) {
  await p.keyboard.press('Tab');
  const e = await opis();
  if (!e) break;                                          // fokus wyszedł z dokumentu = koniec strony
  if (widziane.has(e.id)) {
    if (widziane.get(e.id) === 0) break;                  // pełny cykl od pierwszego elementu – koniec (w oknie: pułapka zamierzona)
    problemy.push(`pułapka/cykl fokusu (2.1.2): po ${i} krokach powrót do <${e.tag}> „${e.nazwa}”`); break;
  }
  widziane.set(e.id, i);
  const bez = await stylBezFokusu(e.id);
  await p.evaluate((id) => document.querySelector(`[data-kb-id="${id}"]`).focus(), e.id);
  if (bez === e.styl) problemy.push(`fokus niewidoczny (2.4.7): <${e.tag}> „${e.nazwa}”`);
  if (!e.nazwa) problemy.push(`element z fokusem bez nazwy (4.1.2): <${e.tag}> w (${e.left},${e.top})`);
  if (kontener && !(await p.evaluate(([id, k]) => !!document.querySelector(k)?.contains(document.querySelector(`[data-kb-id="${id}"]`)), [e.id, kontener])))
    problemy.push(`fokus poza oknem ${kontener} (2.4.3, wzorzec dialogu): <${e.tag}> „${e.nazwa}”`);
  if (poprzedni && e.top < poprzedni.top - 40) problemy.push(`kolejność fokusu wstecz (2.4.3): „${poprzedni.nazwa}” → „${e.nazwa}”`);
  kolejnosc.push(`${String(i + 1).padStart(2)}. <${e.tag}> „${e.nazwa}” (${e.left},${e.top})`);
  poprzedni = e;
}
if (kontener) {                                           // po ostatnim elemencie okna fokus nie może uciec pod spód
  for (let j = 0; j < 3; j++) {
    await p.keyboard.press('Tab');
    const e2 = await opis();
    if (!e2) continue;
    const wewn = await p.evaluate(([id, k]) => !!document.querySelector(k)?.contains(document.querySelector(`[data-kb-id="${id}"]`)), [e2.id, kontener]);
    if (!wewn) problemy.push(`fokus ucieka z okna ${kontener} pod spód (brak pułapki fokusu w dialogu): <${e2.tag}> „${e2.nazwa}”`);
    break;
  }
  const dialog = await p.evaluate((k) => { const el = document.querySelector(k); const d = el?.matches('[role=dialog],dialog') ? el : el?.querySelector('[role=dialog],dialog');
    return d ? { modal: d.getAttribute('aria-modal') === 'true' || d.tagName === 'DIALOG', nazwa: !!(d.getAttribute('aria-labelledby') || d.getAttribute('aria-label')) } : null; }, kontener);
  if (!dialog) problemy.push(`okno ${kontener} bez role="dialog" (4.1.2)`);
  else { if (!dialog.modal) problemy.push('dialog bez aria-modal="true"'); if (!dialog.nazwa) problemy.push('dialog bez nazwy (aria-labelledby/aria-label)'); }
}
console.log(`KLAWIATURA ${url}: elementów w kolejności Tab: ${kolejnosc.length}, problemy: ${problemy.length}`);
for (const k of kolejnosc) console.log('  ' + k);
for (const pr of problemy) console.log('  ✘ ' + pr);
await b.close();
process.exit(problemy.length ? 1 : 0);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `pa11y` · danaco-id-1042 · plik `scripts/test-klawiatury.mjs`
