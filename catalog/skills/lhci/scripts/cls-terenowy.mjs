// skill: lhci
// danaco-id: danaco-id-1033
// program: lhci
// plik: scripts/cls-terenowy.mjs
// CLS mierzony w prawdziwej przeglądarce (PerformanceObserver layout-shift) przez N ms po załadowaniu –
// uzupełnienie Lighthouse, który w profilu mobilnym (symulowane dławienie) może nie zarejestrować późnych przesunięć.
// Użycie: node cls-terenowy.mjs URL [ms=2500]
import { createRequire } from 'node:module';
const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
const { chromium } = require('playwright');
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 412, height: 823 } });
await p.addInitScript(() => { window.__cls = 0; new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true }); });
await p.goto(process.argv[2]); await p.waitForTimeout(Number(process.argv[3] || 2500));
console.log(`CLS (PerformanceObserver, po ${process.argv[3] || 2500} ms):`, (await p.evaluate(() => window.__cls)).toFixed(3));
await b.close();

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `lhci` · danaco-id-1033 · plik `scripts/cls-terenowy.mjs`
