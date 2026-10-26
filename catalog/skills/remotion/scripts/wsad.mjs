// skill: remotion
// danaco-id: danaco-id-1166
// program: remotion
// plik: scripts/wsad.mjs
// Wsadowy render wariantów: JEDEN bundle, wiele renderMedia. Użycie: node wsad.mjs src/index.jsx Karta warianty.json wyniki/ [concurrency]
import { bundle } from '@remotion/bundler';
import { renderMedia, selectComposition } from '@remotion/renderer';
import fs from 'node:fs'; import path from 'node:path';
const [wejscie, id, plikDanych, katalog, conc = '4'] = process.argv.slice(2);
const warianty = JSON.parse(fs.readFileSync(plikDanych, 'utf8'));
fs.mkdirSync(katalog, { recursive: true });
const t0 = Date.now();
const serveUrl = await bundle({ entryPoint: path.resolve(wejscie), publicDir: path.resolve('public') });
console.log(`bundle: ${((Date.now() - t0) / 1000).toFixed(1)} s`);
for (const [i, props] of warianty.entries()) {
  const t = Date.now();
  const composition = await selectComposition({ serveUrl, id, inputProps: props });
  const out = path.join(katalog, `${String(i).padStart(3, '0')}.mp4`);
  await renderMedia({ composition, serveUrl, codec: 'h264', outputLocation: out, inputProps: props,
                      concurrency: Number(conc), colorSpace: 'bt709' });
  console.log(`${out}: ${((Date.now() - t) / 1000).toFixed(1)} s  ${props.nazwa}`);
}
console.log(`razem: ${((Date.now() - t0) / 1000).toFixed(1)} s`);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `remotion` · danaco-id-1166 · plik `scripts/wsad.mjs`
