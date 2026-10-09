---
name: sharp
description: "sharp na serwerze Danaco — szybka obróbka obrazów (libvips 8.18) z wiersza poleceń (sharp-cli 6.1) i w skryptach Node (biblioteka sharp 0.35): zmiana rozmiaru i kadrowanie (także „inteligentne” attention), obrót według EXIF, konwersja do WebP/AVIF/JPEG/PNG/TIFF/GIF z kontrolą jakości i wysiłku kodera, łańcuchy operacji, znak wodny (composite), wyostrzanie, korekty, metadane (domyślnie usuwane — prywatność GPS), zestawy responsywne srcset, miniatury, placeholdery LQIP i kolor dominujący, wsad katalogów. Użyj, gdy pada „zmniejsz zdjęcia na stronę”, „zrób WebP/AVIF”, „miniatury kwadratowe”, „srcset do <picture>”, „znak wodny”, „usuń GPS ze zdjęć”, „obróbka obrazów w Node”. Wsad bez Node i kolejki — vips/vipsthumbnail; najmniejszy AVIF jednego pliku — avifenc; metadane szczegółowo — exiftool; usuwanie tła — rembg."
license: sharp i sharp-cli — Apache-2.0; libvips — LGPL-2.1+; użycie komercyjne dozwolone.
---

# sharp — obróbka obrazów w wierszu poleceń i w Node

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`sharp` to najpopularniejsza biblioteka obróbki obrazów w Node.js, oparta na libvips (strumieniowe,
wielowątkowe przetwarzanie — szybkie i oszczędne w pamięci). Na serwerze są dwie formy:

- **polecenie `sharp`** (sharp-cli 6.1.0) — konwersja i obróbka bez pisania kodu, także wsadowo
  (wzorce plików), z łańcuchami operacji;
- **biblioteka `sharp` 0.35.4** (libvips 8.18.6) — do własnych skryptów Node (generatory stron,
  potoki obrazów, API).

Zmierzone (01.10.2026, JPEG 3000×2000, 2,1 MB → szerokość 1600 px, jakość 75):

| Format | Czas | Rozmiar |
|---|---:|---:|
| WebP | 0,17 s | 72 KB |
| JPEG | 0,10 s | 161 KB |
| AVIF | 3,87 s | 232 KB* |
| PNG | 0,13 s | 4,6 MB |

\*Obraz testowy to szum fraktalny — AVIF na takich danych bywa większy od WebP; na prawdziwych
zdjęciach AVIF jest zwykle 20–40% mniejszy od WebP przy tej samej jakości, ale koduje się dużo dłużej.

Kiedy sięgać:
- obrazy na stronę: zmniejszenie, WebP/AVIF, zestawy responsywne, miniatury;
- obróbka w skrypcie Node (generator strony, Astro/Next, API uploadu);
- wsad zdjęć klienta z usunięciem metadanych (GPS) i obrotem według EXIF;
- znaki wodne, ramki, rozszerzanie płótna.

Kiedy NIE — i czym:

| Zadanie | Narzędzie | Dlaczego |
|---|---|---|
| Wsad bez Node, miniatury tysięcy zdjęć | `vips`, `vipsthumbnail` (skill `vips`) | ten sam silnik, bez warstwy Node |
| Najmniejszy pojedynczy AVIF z kontrolą rozmiaru docelowego | `avifenc` (skill `avifenc`) | `--target-size`, więcej opcji kodera |
| JPEG XL, jpegli | `cjxl`, `cjpegli` | nowsze kodeki |
| Szczegółowa edycja metadanych | `exiftool` | sharp tylko kopiuje lub usuwa |
| Usuwanie tła, powiększanie AI | `rembg`, `realesrgan` | sieci neuronowe |
| Złożone operacje graficzne (tekst, efekty, warstwy) | `magick` (skill `magick`) | więcej funkcji, wolniej |
| Optymalizacja istniejących PNG/JPEG bez zmiany wymiarów | `oxipng`, `jpegoptim` (skill `kompresja-obrazow`) | bezstratne odchudzanie |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/sharp` → `/danaco-nexus/danaco-programs/kod/node/bin/sharp` → `…/lib/node_modules/sharp-cli/bin/cli.js` |
| Biblioteka dla skryptów | `/danaco-nexus/danaco-programs/kod/node/lib/node_modules/sharp-cli/node_modules/sharp` (0.35.4) |
| Node | `/danaco-nexus/danaco-programs/kod/node/bin/node` (v26) |

Biblioteki **nie ma** w globalnym `node_modules` pod nazwą `sharp` (`require('sharp')` z samym
`NODE_PATH=…/lib/node_modules` kończy się `Cannot find module 'sharp'`). W skryptach ustaw
`NODE_PATH=/danaco-nexus/danaco-programs/kod/node/lib/node_modules/sharp-cli/node_modules` albo w projekcie
zainstaluj `sharp` przez pnpm (magazyn wspólny). `require('sharp/package.json')` nie zadziała
(pakiet ogranicza `exports`) — wersje: `sharp.versions` (`{ sharp: '0.35.4', vips: '8.18.6', … }`).

## 3. Pliki tymczasowe i cache

sharp nie zapisuje niczego poza plikami wynikowymi. Pamięć podręczna libvips działa w pamięci procesu
(ustawienia `sharp.cache()`); dla wsadu tysięcy plików w jednym procesie warto `sharp.cache(false)`
albo ograniczyć, żeby proces nie rósł. Wyniki — w katalogu projektu lub `$TMPDIR`.

## 4. Polecenie `sharp` — budowa wywołania

```
sharp [opcje globalne] -i WEJŚCIE -o WYJŚCIE [opcje zapisu] [polecenie argumenty] [-- polecenie …]
```

- `-i` plik albo wzorzec w apostrofach (`'zdjecia/*.jpg'`); `-o` plik albo szablon z `{name}`
  (nazwa wejścia bez rozszerzenia), `{ext}`, `{dir}`; bez `-i`/`-o` czyta stdin i pisze stdout.
- `-f FORMAT` (avif, gif, heif, jpeg, jpg, png, tiff, webp), `-q JAKOŚĆ` (1–100).
- Opcje zapisu: `--effort N` (wysiłek kodera: WebP 0–6, AVIF 0–9), `--lossless`, `--nearLossless`,
  `--mozjpeg` (lepsze JPEG), `--progressive`, `--chromaSubsampling 4:4:4` (ostre kolory tekstu),
  `--withMetadata` (zachowaj EXIF/ICC — domyślnie usuwane), `--animated` (wszystkie klatki GIF/WebP).
- Bezpieczeństwo wsadu: `--limitInputPixels N` (odrzuć gigantyczne obrazy), `--failOn none|warning|error`,
  `--timeout s`.
- Polecenia (po opcjach): `resize`, `rotate`, `extract`, `extend`, `flatten`, `composite`, `sharpen`,
  `blur`, `modulate`, `greyscale`, `normalise`, `clahe`, `tint`, `trim`, `flip`, `flop`, `gamma`,
  `linear`, `median`, `threshold`, `negate`… — pełna lista: `sharp --help`, opis polecenia:
  `sharp resize --help`. Kilka poleceń łączy się separatorem `--`.

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Zdjęcia na stronę — zawsze najpierw obrót według EXIF

```bash
sharp -i 'zdjecia/*.jpg' -o 'web/{name}.webp' -f webp -q 78 rotate -- resize 1600
```

Pułapka sprawdzona: zdjęcie z telefonu z `Orientation=6` (obrót 90°) po samym `resize 1600` wychodzi
1600×1067 — **leżące na boku**, bo sharp domyślnie usuwa metadane razem ze znacznikiem orientacji,
a pikseli nie obraca. Z `rotate` (bez kąta = według EXIF) przed `resize` wynik ma właściwą orientację
(2000×3000 → 800×1200 w próbie). Kolejność w łańcuchu ma znaczenie: `rotate -- resize`.

### Przepis 2. Prywatność: metadane (GPS) — domyślnie usuwane

Sprawdzone: wynik zwykłej konwersji nie ma EXIF (brak `GPSLatitude`, `Artist`), a z `--withMetadata`
zachowuje wszystko — także współrzędne GPS (`50 deg 3' 36.00" N`) i autora. Do publikacji **nie**
używaj `--withMetadata`; jeśli trzeba zachować profil kolorów ICC (zdjęcia w Adobe RGB/P3), konwertuj do
sRGB (domyślnie sharp i tak pisze sRGB) albo użyj w Node `.withIccProfile('srgb')`. Kontrola:
`exiftool -s -GPS* wynik.webp` (pusto = dobrze).

### Przepis 3. Miniatury: kadr kwadratowy, także „inteligentny”

```bash
sharp -i zdjecie.jpg -o miniatura.jpg -q 82 rotate -- resize 400 400 --fit cover                 # środek
sharp -i zdjecie.jpg -o miniatura.jpg -q 82 rotate -- resize 400 400 --fit cover --position attention   # najciekawszy obszar
```

`--fit`: `cover` (wypełnij i przytnij), `contain` (zmieść z tłem), `fill` (rozciągnij), `inside`
(zmieść bez powiększania), `outside`. `--position`: `centre`, `north`, `entropy` (najwięcej detali),
`attention` (najjaśniejsze/najbardziej nasycone, skóra) — w Node sprawdzone: kadr 400×400 w 27 ms.
`--withoutEnlargement` nie powiększa małych zdjęć.

### Przepis 4. Zestaw responsywny (srcset) i `<picture>`

Polecenie w pętli:

```bash
for w in 480 960 1600; do
  sharp -i foto.jpg -o "web/foto-$w.webp" -f webp -q 78 rotate -- resize $w
  sharp -i foto.jpg -o "web/foto-$w.avif" -f avif -q 55 --effort 4 rotate -- resize $w
done
```

W Node (sprawdzone — 480/960/1600 px: 23 KB / 76 KB / 207 KB WebP):

```js
const sharp = require('sharp');   // NODE_PATH=/danaco-nexus/danaco-programs/kod/node/lib/node_modules/sharp-cli/node_modules
for (const w of [480, 960, 1600])
  await sharp('foto.jpg').rotate().resize({ width: w }).webp({ quality: 78 }).toFile(`foto-${w}.webp`);
```

```html
<picture>
  <source type="image/avif" srcset="foto-480.avif 480w, foto-960.avif 960w, foto-1600.avif 1600w" sizes="(max-width: 800px) 100vw, 800px">
  <img src="foto-960.webp" srcset="foto-480.webp 480w, foto-960.webp 960w, foto-1600.webp 1600w"
       sizes="(max-width: 800px) 100vw, 800px" width="1600" height="1067" alt="Opis zdjęcia" loading="lazy" decoding="async">
</picture>
```

`width`/`height` w `<img>` (proporcje) zapobiegają przeskokom układu (CLS); `loading="lazy"` dla zdjęć
poniżej pierwszego ekranu, ale NIE dla głównego obrazu strony (LCP — tam `fetchpriority="high"`).

### Przepis 5. Jakość i wysiłek kodera

| Format | Jakość startowa | Uwagi |
|---|---|---|
| WebP | `-q 75–82`, `--effort 4–6` | uniwersalny; przezroczystość; `--nearLossless` dla grafik |
| AVIF | `-q 45–60`, `--effort 4` | mniejsze pliki, wolne kodowanie (3,9 s dla 1600 px w próbie przy domyślnym wysiłku) |
| JPEG | `-q 78–85`, `--mozjpeg`, `--progressive` | zgodność wszędzie; e-maile, dokumenty |
| PNG | `--palette -q 80` (kwantyzacja) | grafiki z małą liczbą kolorów; zdjęć w PNG nie publikuj (4,6 MB w próbie) |

Skale jakości różnych formatów nie są porównywalne (AVIF 50 ≈ WebP 75 ≈ JPEG 80). Dobór pomiarem:
`ssimulacra2 oryginal.png wynik.webp` albo `butteraugli` (skill `jakosc-obrazu-metryki`); cel
ssimulacra2 ≥ 70 dla zdjęć na stronę.

### Przepis 6. Znak wodny / logo w rogu

```bash
magick -size 400x120 xc:none -fill "rgba(255,255,255,0.6)" -font DejaVu-Sans-Bold -pointsize 48 \
  -gravity center -annotate 0 "DANACO" znak.png              # przygotowanie znaku (raz)
sharp -i foto.jpg -o foto-znak.jpg composite znak.png --gravity southeast
```

Sprawdzone: wynik 112 KB z napisem w prawym dolnym rogu. Znak przygotuj w rozmiarze dopasowanym do
wyniku (sharp nie skaluje nakładki) — dla różnych szerokości zdjęć różne pliki znaku albo w Node
skalowanie nakładki do 15–20% szerokości zdjęcia.

### Przepis 7. Płótno, tło, przycięcie marginesów

```bash
sharp -i logo.png -o logo-tlo.jpg flatten --background '#ffffff'           # przezroczystość → białe tło (JPEG)
sharp -i produkt.png -o produkt-kw.png resize 1200 1200 --fit contain --background '#ffffff00'   # kwadrat z przezroczystym marginesem
sharp -i skan.png -o skan-bez-ramek.png trim                                # obcina jednolite marginesy
sharp -i foto.jpg -o foto-ramka.jpg extend 40 40 40 40 --background '#f4f1ff'
```

### Przepis 8. Korekty i poprawa wyglądu

```bash
sharp -i foto.jpg -o lepsze.jpg rotate -- normalise -- sharpen 1           # rozciągnięcie histogramu + lekkie wyostrzenie
sharp -i foto.jpg -o jasniej.jpg modulate --brightness 1.1 --saturation 1.15
sharp -i dokument.jpg -o skan.png greyscale -- clahe 8 8 -- threshold 160   # skan tekstu do czarno-białego
```

Wyostrzanie po zmniejszeniu (`resize -- sharpen`) poprawia odbiór miniatur; nie przesadzaj (`sharpen`
z sigma 0,5–1,5). Do poważnej korekty kolorów zdjęć — darktable/rawtherapee (skille).

Wszystkie polecenia z przepisów 7–8 i `--palette` sprawdzone (kod 0): `trim` przyciął logo z
600×300 do 221×221, `--fit contain` dał 1200×1200 z przezroczystym marginesem.

### Przepis 9. Placeholder (LQIP) i kolor dominujący — szybsze wrażenie ładowania

```js
const sharp = require('sharp');
const meta = await sharp('foto.jpg').metadata();                 // { width: 3000, height: 2000, orientation: 6, format: 'jpeg' }
const { dominant } = await sharp('foto.jpg').stats();             // { r: 88, g: 72, b: 72 } — tło slotu przed załadowaniem
const lqip = await sharp('foto.jpg').rotate().resize(16).blur().toBuffer();   // 350 bajtów (sprawdzone)
const dataUri = `data:image/jpeg;base64,${lqip.toString('base64')}`;
```

Kolor dominujący jako `background-color` kontenera i rozmyty 16-pikselowy placeholder jako
`background-image` (CSS `filter: blur()` lub `image-rendering`) dają natychmiastowy podgląd; właściwy
obraz ładuje się nad nim. Metadane z `metadata()` (wymiary po uwzględnieniu orientacji: zamień
szerokość z wysokością, gdy `orientation` ≥ 5) wpisuj do `width`/`height` w HTML.

### Przepis 10. Wsad katalogu w Node z kontrolą błędów i równoległością

```js
// NODE_PATH=/danaco-nexus/danaco-programs/kod/node/lib/node_modules/sharp-cli/node_modules node wsad.js
const sharp = require('sharp'), fs = require('fs'), path = require('path');
sharp.cache(false); sharp.concurrency(4);             // stała pamięć, 4 wątki libvips na obraz
const we = 'zdjecia', wy = 'web'; fs.mkdirSync(wy, { recursive: true });
const pliki = fs.readdirSync(we).filter(f => /\.(jpe?g|png|webp|heic|tiff?)$/i.test(f));
const bledy = [];
for (let i = 0; i < pliki.length; i += 4) {            // po 4 pliki równolegle
  await Promise.all(pliki.slice(i, i + 4).map(async f => {
    try {
      await sharp(path.join(we, f), { limitInputPixels: 100e6, failOn: 'error' })
        .rotate().resize({ width: 1600, withoutEnlargement: true })
        .webp({ quality: 78, effort: 4 }).toFile(path.join(wy, f.replace(/\.\w+$/, '.webp')));
    } catch (e) { bledy.push(`${f}: ${e.message}`); }
  }));
}
console.log(`gotowe ${pliki.length - bledy.length}/${pliki.length}`); if (bledy.length) console.log(bledy.join('\n'));
```

`limitInputPixels` chroni przed obrazem-bombą (np. 50 000×50 000 px), `failOn: 'error'` odrzuca pliki
uszkodzone zamiast zapisywać śmieci, `withoutEnlargement` nie powiększa małych zdjęć.

### Przepis 11. Obrazy od użytkowników (upload) — bezpieczna normalizacja

Zasada: nigdy nie publikuj pliku wgranego przez użytkownika bez przetworzenia. Każdy upload:
`sharp(bufor, { limitInputPixels: 40e6, failOn: 'error' }).rotate().resize({ width: 2000,
withoutEnlargement: true }).webp({ quality: 80 })` — przetworzenie usuwa metadane (GPS, autora),
złośliwe dane doklejone do pliku i nietypowe profile kolorów, a sprawdzenie `metadata().format` na
liście dozwolonych (`jpeg`, `png`, `webp`, `heif`) odrzuca podszyte rozszerzenia. SVG od użytkowników —
osobny problem (skrypty w SVG); rasteryzuj albo czyść narzędziem `svgo` z wyłączonymi skryptami.

### Przepis 12. Animacje (GIF/WebP)

```bash
sharp -i animacja.gif -o animacja.webp -f webp -q 75 --animated resize 480
```

Bez `--animated` zostaje tylko pierwsza klatka. Animowany WebP jest zwykle kilka razy mniejszy od GIF;
dla krótkich animacji na stronę jeszcze lepsze jest wideo (`<video autoplay muted loop playsinline>`
z AV1/H.264 — skill `svt-av1`) albo AVIF animowany (`avifenc`).

Sprawdzone: GIF 3 klatki → animowany WebP 120×120 (`webpmux -info`: `Features present: animation`).

### Przepis 13. Obraz Open Graph 1200×630 z tytułem (tekst przez nakładkę SVG)

```js
const sharp = require('sharp');
const svg = Buffer.from(`<svg width="1200" height="630">
  <rect width="100%" height="100%" fill="rgba(18,17,42,0.55)"/>
  <text x="60" y="360" font-family="DejaVu Sans" font-weight="bold" font-size="64" fill="#fff">Zażółć gęślą jaźń — Danaco</text>
</svg>`);
await sharp('zdjecie.jpg').resize(1200, 630, { fit: 'cover', position: 'attention' })
  .composite([{ input: svg }]).jpeg({ quality: 85, mozjpeg: true }).toFile('og.jpg');
```

Sprawdzone: 1200×630, 47 KB, polskie znaki poprawne (krój z systemu przez librsvg w libvips). Tak samo
powstają miniatury wpisów blogowych, banery, karty produktów — szablon SVG z polami podmienianymi
w kodzie. SVG nie łamie wierszy — długie tytuły dziel sam (kilka `<text>` lub `<tspan>`), znaki `&`, `<`
w tytułach zamieniaj na encje (`&amp;`), inaczej SVG się nie wczyta. Rozmiary: OG 1200×630 (Facebook,
LinkedIn, X), kwadrat 1080×1080 (Instagram), 1080×1920 (relacje).

### Przepis 14. Kontrola wyników wsadu

```bash
for f in web/*.webp; do identify -format '%f %wx%h %b\n' "$f"; done | sort -k3 -h | tail -5   # największe pliki
exiftool -q -if '$GPSLatitude' -p '$FileName' web/ 2>/dev/null                              # pliki z GPS (ma być pusto)
du -sh zdjecia web                                                                          # zysk rozmiaru całości
```

Największe pliki po konwersji wskazują zdjęcia trudne (szum, drobny detal) — dla nich obniż jakość
o kilka punktów albo zmniejsz szerokość; zysk całości (np. 2,1 MB → 72 KB na pojedynczym zdjęciu w
próbie) pokaż klientowi w raporcie przy optymalizacji strony (Core Web Vitals: LCP).

## 6. Integracja z innymi programami serwera

- `vips`, `vipsthumbnail` — ten sam silnik bez Node (skill `vips`); `magick` — operacje, których sharp
  nie ma (tekst, efekty, złożone kompozycje).
- `avifenc`, `cjxl`, `cjpegli` — kodery do najmniejszych plików; `oxipng`, `jpegoptim` — odchudzanie.
- `exiftool` — kontrola i edycja metadanych; `mat2` — czyszczenie metadanych innych formatów.
- `ssimulacra2`, `butteraugli`, `dssim` — pomiar jakości po kompresji.
- `rembg`, `realesrgan` — tło i powiększanie AI przed sharp.
- `astro`, `next`, `vite` (skille web) — integracja w budowie strony (komponenty obrazów tych frameworków też używają sharp).
- `lighthouse`, `unlighthouse` — pomiar efektu optymalizacji obrazów na stronie (LCP, rozmiar transferu).

## 7. Wydajność

- libvips przetwarza obraz strumieniowo i wielowątkowo: JPEG 3000×2000 → WebP 1600 px w 0,17 s, JPEG w
  0,10 s; AVIF kilkanaście–kilkadziesiąt razy wolniej (3,9 s).
- `sharp.concurrency(n)` — wątki na jeden obraz; równoległość między plikami ustawiaj osobno
  (przepis 10). Na serwerze współdzielonym: 4 × 4 wątki to rozsądne maksimum.
- Pamięć: libvips trzyma pamięć podręczną operacji — w długich wsadach `sharp.cache(false)`.
- `--effort` AVIF/WebP: każdy stopień w górę to wyraźnie dłużej przy kilku procentach mniejszym pliku.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Zdjęcie po zmniejszeniu leży na boku | brak `rotate` przed `resize` (EXIF Orientation) | `rotate -- resize …` (przepis 1) |
| GPS w opublikowanym zdjęciu | użyte `--withMetadata` | bez tej opcji; kontrola `exiftool -GPS*` |
| `Cannot find module 'sharp'` w skrypcie | biblioteka tylko wewnątrz sharp-cli | `NODE_PATH=…/sharp-cli/node_modules` albo `pnpm add sharp` |
| `ERR_PACKAGE_PATH_NOT_EXPORTED` przy `sharp/package.json` | pole `exports` pakietu | `sharp.versions` |
| AVIF koduje się bardzo długo | domyślny/wysoki `effort` | `--effort 2–4`, mniejsze wymiary |
| Animacja ma jedną klatkę | brak `--animated` | `--animated` |
| Znak wodny za duży/mały | nakładka nie jest skalowana | przygotuj znak w rozmiarze wyniku |
| Proces rośnie w pamięci przy wsadzie | pamięć podręczna libvips | `sharp.cache(false)` |
| `Input image exceeds pixel limit` | ochrona przed obrazem-bombą | świadomie podnieś `limitInputPixels` albo odrzuć plik |
| Kolory „spłowiałe” po konwersji | profil Adobe RGB/P3 pominięty | konwersja do sRGB (domyślna) zamiast usuwania profilu ręcznie |
| Tekst SVG w nakładce się nie pojawia | znak `&`/`<` w tytule albo brak kroju | encje XML; krój zainstalowany w systemie (`fc-list`) |
| Kafelek OG ucina tytuł | SVG nie łamie wierszy | ręczny podział na `<tspan>` |

## 9. Checklista

- [ ] `rotate` przed `resize` w każdym potoku zdjęć.
- [ ] Metadane usunięte (bez `--withMetadata`) — kontrola GPS.
- [ ] Format i jakość dobrane do treści (WebP domyślnie, AVIF gdy czas kodowania nie gra roli, JPEG dla zgodności).
- [ ] Zestaw szerokości dla `srcset`, wymiary w HTML, `loading="lazy"` poza LCP.
- [ ] Wsad: `limitInputPixels`, `failOn`, lista błędów, `withoutEnlargement`.
- [ ] Uploady użytkowników zawsze przetwarzane przed publikacją (format z listy dozwolonych, limit pikseli).
- [ ] Obrazy Open Graph/społecznościowe w rozmiarach kanałów, tytuł czytelny na miniaturze.
- [ ] Raport zysku (rozmiar przed/po) przy optymalizacji istniejącej strony.

## 10. Ścieżka nauki

Zasada: każdy potok zdjęć ma trzy stałe elementy — `rotate` (orientacja), brak `--withMetadata`
(prywatność) i `withoutEnlargement` (nie powiększaj małych plików); wszystko inne (format, jakość,
szerokości) dobierasz do strony i mierzysz.

1. Przepisy 1–3 — poprawny obrót, prywatność, miniatury.
2. Przepisy 4–5 — obrazy responsywne i dobór jakości.
3. Przepisy 6–8, 12 — znak wodny, płótno, korekty, animacje.
4. Przepisy 9–11 — Node: placeholdery, wsad, bezpieczne uploady.

## 11. Licencja

sharp i sharp-cli — Apache-2.0; libvips — LGPL-2.1+; kodeki (libwebp, libheif/aom, mozjpeg) — licencje
BSD/MIT. Zdjęcia klienta i wizerunki — według praw do materiału.
