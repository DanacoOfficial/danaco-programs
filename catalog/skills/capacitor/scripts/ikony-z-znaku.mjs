#!/usr/bin/env node
// skill: capacitor
// danaco-id: danaco-id-1248
// program: capacitor
// plik: scripts/ikony-z-znaku.mjs
// Z jednego znaku SVG (kolor znaku jako currentColor, akcent #e2570f) składa pliki źródłowe dla capacitor-assets:
// icon-foreground.png (1024, przezroczyste, znak w strefie bezpiecznej 61%), icon-only.png (ikona pełna dla Androida 7), icon-background.png (kolor tła), splash.png i splash-dark.png (2732).
// Użycie: node ikony-z-znaku.mjs ZNAK.svg KATALOG_ASSETS --tlo-ikony '#14130f' --znak-ikony '#f4efe6'
//   --tlo-jasne '#f4efe6' --znak-jasny '#1b1a16' --tlo-ciemne '#14130f' --znak-ciemny '#f1ece0'
//   [--akcent-jasny '#c2410c'] [--akcent-ciemny '#ff7a3d'] [--znak-na-ekranie 700]
import { createRequire } from 'node:module';
import { readFile, mkdir } from 'node:fs/promises';
import { join, resolve } from 'node:path';

const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
process.env.PLAYWRIGHT_BROWSERS_PATH ||= '/danaco-nexus/danaco-programs/web/playwright';
const { chromium } = require('playwright');

const arg = process.argv.slice(2);
const opcja = (nazwa, domyslna) => (arg.includes(nazwa) ? arg[arg.indexOf(nazwa) + 1] : domyslna);
const [zrodlo, katalog] = arg.filter((a, i) => !a.startsWith('--') && !arg[i - 1]?.startsWith('--')).map((a) => resolve(a));
if (!zrodlo || !katalog) { console.error('użycie: ikony-z-znaku.mjs ZNAK.svg KATALOG_ASSETS [opcje]'); process.exit(2); }
const svg = await readFile(zrodlo, 'utf8');
await mkdir(katalog, { recursive: true });

const kolorowy = (znak, akcent) => svg.replaceAll('currentColor', znak).replaceAll('#e2570f', akcent);
const przegladarka = await chromium.launch();

async function zapisz(plik, bok, tlo, znak, akcent, rozmiarZnaku) {
  const strona = await przegladarka.newPage({ viewport: { width: bok, height: bok } });
  const margines = (bok - rozmiarZnaku) / 2;
  await strona.setContent(`<body style="margin:0;background:${tlo ?? 'transparent'}"><div style="position:absolute;left:${margines}px;top:${margines}px;width:${rozmiarZnaku}px;height:${rozmiarZnaku}px">${znak ? kolorowy(znak, akcent).replace('<svg', '<svg width="100%" height="100%"') : ''}</div></body>`);
  await strona.screenshot({ path: join(katalog, plik), omitBackground: !tlo });
  await strona.close();
  console.log(`${plik}\t${bok}x${bok}`);
}

const akcentJasny = opcja('--akcent-jasny', '#c2410c');
const akcentCiemny = opcja('--akcent-ciemny', '#ff7a3d');
const naEkranie = Number(opcja('--znak-na-ekranie', 700));
await zapisz('icon-foreground.png', 1024, null, opcja('--znak-ikony', '#f4efe6'), '#e2570f', 800);
await zapisz('icon-only.png', 1024, opcja('--tlo-ikony', '#14130f'), opcja('--znak-ikony', '#f4efe6'), '#e2570f', 880);
await zapisz('icon-background.png', 1024, opcja('--tlo-ikony', '#14130f'), null, '', 1024);
await zapisz('splash.png', 2732, opcja('--tlo-jasne', '#f4efe6'), opcja('--znak-jasny', '#1b1a16'), akcentJasny, naEkranie);
await zapisz('splash-dark.png', 2732, opcja('--tlo-ciemne', '#14130f'), opcja('--znak-ciemny', '#f1ece0'), akcentCiemny, naEkranie);
await przegladarka.close();
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `capacitor` · danaco-id-1248 · plik `scripts/ikony-z-znaku.mjs`
