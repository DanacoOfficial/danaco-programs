// Obraz Open Graph 1200x630 z tekstu: satori (SVG) + @resvg/resvg-js (PNG), bez przeglądarki.
// Uruchom w katalogu z dowiązaniem node_modules (patrz SKILL.md, sekcja 2):
//   cp og-obraz.mjs $KAT/ && cd $KAT && node og-obraz.mjs "Tytuł wpisu" "danaco.pl / blog" og.png
// Sprawdzone 01.10.2026: satori 52-57 ms, resvg 209-300 ms, PNG ~186 kB, polskie znaki poprawne.
import fs from 'fs';
import satori from 'satori';
import { Resvg } from '@resvg/resvg-js';

const [tytul = 'Tytuł', nadtytul = '', wyjscie = 'og.png'] = process.argv.slice(2);
const K = '/danaco-nexus/danaco-programs/zasoby/kroje/fontshare/satoshi/';
const fonts = [
  { name: 'Satoshi', data: fs.readFileSync(K + 'Satoshi-Regular.otf'), weight: 400, style: 'normal' },
  { name: 'Satoshi', data: fs.readFileSync(K + 'Satoshi-Bold.otf'), weight: 700, style: 'normal' },
];
// Twarda spacja po jednoliterowych spójnikach i przed liczbami - bez „sierot” na końcu wiersza.
const bezSierot = (t) => t.replace(/(?<=^|[\s\u00a0])([aiouwzAIOUWZ]|\d+) /g, '$1\u00a0');

const drzewo = {
  type: 'div',
  props: {
    style: { width: '100%', height: '100%', display: 'flex', flexDirection: 'column',
      justifyContent: 'space-between', padding: 72, color: '#f4f1ea', fontFamily: 'Satoshi',
      background: 'linear-gradient(135deg,#12112a,#3b2f8f)' },
    children: [
      { type: 'div', props: { style: { fontSize: 28, opacity: 0.8 }, children: nadtytul } },
      { type: 'div', props: { style: { fontSize: tytul.length > 60 ? 56 : 68, fontWeight: 700, lineHeight: 1.1 },
        children: bezSierot(tytul) } },
      { type: 'div', props: { style: { fontSize: 26 }, children: 'Nexus' } },
    ],
  },
};
const svg = await satori(drzewo, { width: 1200, height: 630, fonts });
const png = new Resvg(svg, { fitTo: { mode: 'width', value: 1200 } }).render().asPng();
fs.writeFileSync(wyjscie, png);
console.log(`${wyjscie}: ${png.length} B`);
