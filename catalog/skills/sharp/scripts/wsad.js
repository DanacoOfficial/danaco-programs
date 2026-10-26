#!/usr/bin/env node
// skill: sharp
// danaco-id: danaco-id-0993
// program: sharp
// plik: scripts/wsad.js
const sharp = require('sharp');
const fs = require('fs');
const path = require('path');

async function main() {
  const [we, wy, szer = '1600', jak = '78'] = process.argv.slice(2);
  if (!we || !wy) {
    console.error('Użycie: node wsad.js KATALOG_WE KATALOG_WY [szerokość] [jakość]');
    process.exit(2);
  }
  sharp.cache(false);
  sharp.concurrency(4);
  fs.mkdirSync(wy, { recursive: true });
  const pliki = fs.readdirSync(we).filter((f) => /\.(jpe?g|png|webp|heic|tiff?)$/i.test(f));
  const bledy = [];
  for (let i = 0; i < pliki.length; i += 4) {
    await Promise.all(pliki.slice(i, i + 4).map(async (f) => {
      try {
        await sharp(path.join(we, f), { limitInputPixels: 100e6, failOn: 'error' })
          .rotate()
          .resize({ width: Number(szer), withoutEnlargement: true })
          .webp({ quality: Number(jak), effort: 4 })
          .toFile(path.join(wy, f.replace(/\.\w+$/, '.webp')));
      } catch (e) {
        bledy.push(`${f}: ${e.message}`);
      }
    }));
  }
  console.log(`gotowe ${pliki.length - bledy.length}/${pliki.length}`);
  if (bledy.length) {
    console.error(bledy.join('\n'));
    process.exit(1);
  }
}

main();

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `sharp` · danaco-id-0993 · plik `scripts/wsad.js`
