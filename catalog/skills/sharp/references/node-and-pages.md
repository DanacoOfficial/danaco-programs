---
skill: sharp
danaco-id: danaco-id-0993
program: sharp
plik: references/node-and-pages.md
temat: "Biblioteka sharp w skryptach Node: srcset i picture, placeholder LQIP, obraz Open Graph, bezpieczne uploady"
---

# sharp w skryptach Node i na stronach

## Kiedy czytać ten plik

Gdy obrazy powstają w kodzie (generator strony, API uploadu, skrypt Node), gdy trzeba przygotować
zestaw `srcset` z elementem `<picture>`, placeholder ładowania, obraz Open Graph z tytułem albo
bezpiecznie znormalizować pliki od użytkowników. Polecenie `sharp` w powłoce opisuje `SKILL.md`.

## Dostęp do biblioteki

Biblioteka 0.35.4 leży wewnątrz sharp-cli; samo `require('sharp')` bez ścieżki kończy się
`Cannot find module 'sharp'`. Ustaw:

```bash
export NODE_PATH=/danaco-nexus/danaco-programs/code/node/lib/node_modules/sharp-cli/node_modules
node -e "console.log(require('sharp').versions.vips)"     # 8.18.6
```

W projekcie z własnym `package.json` dodaj `sharp` przez `pnpm add sharp`. `require('sharp/package.json')`
nie działa (pole `exports`) — wersje daje `sharp.versions`.

## Zestaw srcset i picture

```js
const sharp = require('sharp');
for (const w of [480, 960, 1600]) {
  await sharp('foto.jpg').rotate().resize({ width: w }).webp({ quality: 78 }).toFile(`foto-${w}.webp`);
  await sharp('foto.jpg').rotate().resize({ width: w }).avif({ quality: 55, effort: 4 }).toFile(`foto-${w}.avif`);
}
```

```html
<picture>
  <source type="image/avif" srcset="foto-480.avif 480w, foto-960.avif 960w, foto-1600.avif 1600w" sizes="(max-width: 800px) 100vw, 800px">
  <img src="foto-960.webp" srcset="foto-480.webp 480w, foto-960.webp 960w, foto-1600.webp 1600w"
       sizes="(max-width: 800px) 100vw, 800px" width="1600" height="1067" alt="Opis zdjęcia" loading="lazy" decoding="async">
</picture>
```

`width` i `height` w `<img>` zapobiegają przeskokom układu (CLS). `loading="lazy"` tylko poniżej
pierwszego ekranu; główny obraz strony (LCP) dostaje `fetchpriority="high"`.

## Wymiary po orientacji, kolor dominujący, LQIP

```js
const m = await sharp('foto.jpg').metadata();     // width 640, height 853, orientation 6
const wymiary = m.autoOrient;                     // { width: 853, height: 640 } — do atrybutów HTML
const { dominant } = await sharp('foto.jpg').stats();
const lqip = await sharp('foto.jpg').rotate().resize(16).blur().toBuffer();   // ok. 340 bajtów
const dataUri = `data:image/jpeg;base64,${lqip.toString('base64')}`;
```

Kolor dominujący jako `background-color` kontenera i rozmyty 16-pikselowy obraz jako tło dają
natychmiastowy podgląd, nad którym ładuje się właściwe zdjęcie.

## Obraz Open Graph 1200×630 z tytułem

```js
const svg = Buffer.from(`<svg width="1200" height="630"><rect width="100%" height="100%" fill="rgba(18,17,42,0.55)"/>
  <text x="60" y="360" font-family="DejaVu Sans" font-weight="bold" font-size="64" fill="#fff">Zażółć gęślą jaźń</text></svg>`);
await sharp('zdjecie.jpg').rotate().resize(1200, 630, { fit: 'cover', position: 'attention' })
  .composite([{ input: svg }]).jpeg({ quality: 85, mozjpeg: true }).toFile('og.jpg');
```

Sprawdzone 10.10.2026: 1200×630, polskie znaki poprawne (krój z systemu przez librsvg). SVG nie łamie
wierszy — długi tytuł dziel na `<tspan>`; znaki `&` i `<` zamieniaj na encje, inaczej SVG się nie
wczyta. Rozmiary kanałów: 1200×630 (Facebook, LinkedIn, X), 1080×1080, 1080×1920 (relacje).

## Pliki od użytkowników

Nigdy nie publikuj wgranego pliku bez przetworzenia:

```js
const obraz = sharp(bufor, { limitInputPixels: 40e6, failOn: 'error' });
const { format } = await obraz.metadata();
if (!['jpeg', 'png', 'webp', 'heif'].includes(format)) throw new Error('niedozwolony format');
await obraz.rotate().resize({ width: 2000, withoutEnlargement: true }).webp({ quality: 80 }).toFile(cel);
```

Przetworzenie usuwa metadane (GPS, autora) i dane doklejone do pliku; lista formatów odrzuca podszyte
rozszerzenia; `limitInputPixels` chroni przed obrazem-bombą. SVG od użytkowników rasteryzuj albo czyść
`svgo` — może zawierać skrypty.

## Wsad w jednym procesie

Gotowy skrypt: `scripts/wsad.js` (opis w `SKILL.md`). Zasady: `sharp.cache(false)` w długich wsadach
(stała pamięć), `sharp.concurrency(4)` na serwerze współdzielonym, po 4 pliki równolegle, lista błędów
zamiast przerwania całego wsadu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sharp` · danaco-id-0993 · plik `references/node-and-pages.md`
