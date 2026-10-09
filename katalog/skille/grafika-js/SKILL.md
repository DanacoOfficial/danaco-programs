---
name: grafika-js
description: Jedenaście bibliotek JavaScript do grafiki i koloru zainstalowanych razem w jednym katalogu node_modules (nie osobne polecenia, tylko `require`/`import` z poziomu własnego skryptu Node) — culori i colorjs.io (nauka o kolorze, kontrast, konwersje), material-color-utilities i leonardo-contrast-colors (systemy kolorystyczne z gwarantowanym kontrastem WCAG), satori (JSX/HTML do SVG/PNG bez przeglądarki), opentype.js (odczyt krojów pisma programowo), paper i roughjs (grafika wektorowa/szkicowa bez DOM), pdf-lib (tworzenie PDF od zera), ag-psd (odczyt/zapis plików Photoshop PSD), vtracer (rastr do wektora). Sięgaj po ten skill, gdy potrzebny jest fragment funkcjonalności JS w skrypcie Node bez instalowania pakietów — kontrast dostępności, paleta z gwarantowaną czytelnością, obraz z JSX, odczyt kroju/PSD, wektoryzacja.
---

# grafika-js — kolor, obrazy z kodu, PDF i wektoryzacja w Node

## 1. Co to jest

Współdzielony `node_modules` (`/danaco-nexus/danaco-programs/grafika/mermaid/program/node_modules`) z
bibliotekami używanymi we **własnym skrypcie Node** (systemowy `node` v26). Wersje sprawdzone
01.10.2026:

| Biblioteka | Wersja | Stan | Zadanie |
|---|---|---|---|
| `culori` | 4.0.2 | działa | przestrzenie barw (OKLCH), gradienty, mieszczenie w gamucie |
| `colorjs.io` | 0.7.1 | działa | kontrast WCAG 2.1 i APCA, CSS Color 4 |
| `@adobe/leonardo-contrast-colors` | 1.1.0 | działa | skala koloru o zadanych kontrastach |
| `@material/material-color-utilities` | 0.4.0 | **niesprawna** (brak pliku `dynamiccolor/dynamic_color`) | — |
| `satori` | 0.33.5 | działa | drzewo elementów → SVG (obrazy OG, miniatury) |
| `@resvg/resvg-js` | — | działa | SVG → PNG w tym samym procesie |
| `pdf-lib` | 1.17.1 | działa (polskie znaki tylko z fontkit, przepis C) | PDF od zera, edycja PDF |
| `opentype.js` | 2.0.0 | działa (`parse`, nie `loadSync`) | metryki i kontury kroju |
| `paper` | 0.12.18 | działa | ścieżki, operacje logiczne na kształtach → SVG |
| `roughjs` | 4.6.6 | działa | kształty „rysowane odręcznie” |
| `ag-psd` | 31.0.2 | zapis działa, **odczyt nie** (brak Canvas) | zapis PSD |
| `@visioncortex/vtracer` | 1.0.0-alpha.4 | działa (opcje camelCase!) | rastr → SVG |

**Kiedy nie:** gotowe CLI istnieje → użyj go (`pdfcpu`, `autotrace`/`wektoryzacja`, `resvg`,
`dembrandt --wcag`); pełna strona HTML/CSS do obrazu → Chromium (`pagedjs-cli`, skill
`biblioteki-npm-do-osadzenia` sekcja 2); odczyt PSD z pikselami → `gimp`.

## 2. Uruchamianie

```bash
K=$TMPDIR/grafika; mkdir -p $K && cd $K
ln -sfn /danaco-nexus/danaco-programs/grafika/mermaid/program/node_modules node_modules
node skrypt.mjs
```
Importy ESM rozwiązują się względem **położenia pliku skryptu**, nie `cwd` — skrypt musi leżeć w
katalogu z dowiązaniem. `NODE_PATH` nie działa dla `import 'culori'`. Gotowe skrypty z
`references/` kopiuj do `$K` i tam uruchamiaj. Wszystko działa bez sieci; operacje trwają
milisekundy (paper ~0,5 s z inicjalizacją).

## 3. Kolor — wiedza i przepisy

### Pojęcia, które decydują o jakości
- **OKLCH** (`l` jasność 0–1, `c` nasycenie, `h` odcień) jest percepcyjnie równomierna: ten sam
  krok `l` wygląda jak ten sam krok jasności dla każdego odcienia. Skale tonalne i gradienty buduj
  w OKLCH, nie w HSL (HSL: żółty i niebieski o tej samej „jasności” mają zupełnie inny kontrast).
- **Gamut**: nie każda kombinacja OKLCH istnieje w sRGB. `c.displayable({...baza, l:0.97, c:0.23})`
  → `false` (sprawdzone) — bardzo jasne i bardzo ciemne tony muszą mieć mniejsze `c`;
  `c.clampChroma(kolor, 'oklch')` przycina nasycenie, zachowując odcień i jasność.
- **Kontrast WCAG 2.1**: 4,5:1 tekst zwykły, 3:1 tekst ≥ 24 px (lub ≥ 18,66 px pogrubiony) i
  elementy interfejsu, 7:1 poziom AAA. **APCA** (przyszłe WCAG 3) lepiej ocenia jasny tekst na
  ciemnym tle; orientacyjnie |Lc| ≥ 75 tekst ciągły, ≥ 60 tekst średni, ≥ 45 duże nagłówki.
- **Tło niejednolite** (gradient, zdjęcie): kontrast liczysz względem **najjaśniejszego** (dla
  jasnego tekstu) miejsca pod tekstem, nie średniej.

### Przepis A — audyt kontrastu palety (sprawdzone 01.10.2026)
```js
import Color from 'colorjs.io';
const tlo = new Color('#12112a');
for (const fg of ['#f4f1ea', '#8b7cf6', '#7c5cff']) {
  const f = new Color(fg);
  console.log(fg, f.contrast(tlo, 'WCAG21').toFixed(2), f.contrast(tlo, 'APCA').toFixed(1));
}
```
| Kolor tekstu | na #12112a WCAG / APCA | na #3b2f8f (jasny koniec gradientu) WCAG |
|---|---|---|
| #f4f1ea | 16,34 / 96,7 | 9,36 — dobrze wszędzie |
| #8b7cf6 | 5,54 / 42,6 | **3,17** — tylko duży tekst, i to nie w jasnym rogu |
| #7c5cff | 4,24 / 33,5 | **2,43** — nie na tekst |
Wniosek z próby: akcent marki `#7c5cff` nie nadaje się na tekst na ciemnym tle; na tekst użyj
jaśniejszego tonu z tej samej skali (przepis B).

### Przepis B — skala o gwarantowanym kontraście (leonardo)
```js
import * as L from '@adobe/leonardo-contrast-colors';
const kolor = new L.Color({ name: 'fiolet', colorKeys: ['#7c5cff'], ratios: [3, 4.5, 7], colorSpace: 'OKLCH' });
const tlo = new L.BackgroundColor({ name: 'tlo', colorKeys: ['#ffffff'], ratios: [1] });
new L.Theme({ colors: [kolor], backgroundColor: tlo, lightness: 100 }).contrastColorValues;
// ['#9484ff', '#7a59fc', '#5f35d9']  -> zmierzone colorjs: 3.00, 4.50, 7.01
```
Kontrole krzyżowe colorjs potwierdziły zadane stosunki co do setnej. Właściwość `colorSpace`
(camelCase) — stara `colorspace` daje ostrzeżenie o wycofaniu. Material You (`themeFromSourceColor`)
nie działa w tej instalacji — zamiast tego ręczna skala tonalna:
```js
import * as c from 'culori';
const baza = c.oklch('#7c5cff');   // {l:0.599, c:0.2299, h:286.2}
[0.97,0.9,0.8,0.7,0.6,0.5,0.4,0.3,0.2].map(l => c.formatHex(c.clampChroma({...baza, l}, 'oklch')));
// #f4f4ff #dadaff #b8b4ff #988bff #7c5dff #6239dc #4a03b9 #30007e #170046
```
Kryteria dobrej palety: 9–11 tonów, ton bazowy marki na swoim miejscu (tu 0,6), dla każdej pary
„tekst/tło” używanej w projekcie zmierzony kontrast ≥ wymaganego, warianty jasny/ciemny sprawdzone
osobno. Wynik zapisuj jako tokeny (skill `tokeny-projektowe`).

## 4. Obrazy z kodu — satori + resvg

### Przepis C — obraz Open Graph 1200×630
`references/og-obraz.mjs` (sprawdzony): `node og-obraz.mjs "Tytuł" "danaco.pl / blog" og.png`.
Pomiar 01.10.2026: satori 52–57 ms, resvg 209–300 ms, PNG ~180 kB, polskie znaki poprawne.

Wiedza o satori (sprawdzone):
- Obsługuje **tylko flexbox**: `display: grid` → `Invalid value for CSS property "display". Allowed
  values: "flex" | "block" | "contents" | "none" | "-webkit-box"`.
- `<div>` z więcej niż jednym dzieckiem **musi** mieć `display: flex` (inaczej błąd „Expected <div>
  to have explicit display: flex…”).
- Krój: dane TTF/OTF (nie WOFF2) przekazane w `fonts`; każda grubość osobno (`weight: 400`, `700`).
  Znaków spoza kroju (cyrylica, emoji przy Satoshi) satori **nie zgłasza** — rysuje puste miejsca.
  Sprawdź krój pod kątem potrzebnych alfabetów (`opentype.js`, przepis F) albo dodaj krój zapasowy.
- `linear-gradient`, `border-radius`, `opacity`, `box-shadow` działają; `transform` w ograniczonym
  zakresie; brak `z-index` — kolejność warstw = kolejność w drzewie.

Kryteria dobrego obrazu OG: 1200×630 (proporcja 1,91:1), tytuł ≤ 2–3 wiersze, krój ≥ 56 px (obraz
oglądany jako miniatura ~500 px szerokości), istotna treść z marginesem ≥ 60 px (platformy przycinają
do kwadratu/4:3), kontrast tekstu wg przepisu A **w najjaśniejszym miejscu tła**, PNG < 300 kB
(albo JPEG q85 dla zdjęć), **bez sierot**: po jednoliterowych spójnikach (a, i, o, u, w, z) i między
liczbą a słowem twarda spacja U+00A0 — skrypt robi to funkcją `bezSierot` (sprawdzone: „w 3” przeszło
do następnego wiersza razem z „minuty”, zamiast wisieć na końcu pierwszego).

Weryfikacja: `magick identify og.png` (1200×630), obejrzyj PNG, pomiar kontrastu tekstu
pikselami tła: `magick og.png -crop 200x60+X+Y -format "%[fx:mean]" info:`.

## 5. PDF — pdf-lib

### Pułapka polskich znaków (sprawdzone 01.10.2026)
Czcionki standardowe (`StandardFonts.Helvetica` itd.) kodują tylko WinAnsi:
`drawText('Zażółć')` → **`WinAnsi cannot encode "ż" (0x017c)`**. Potrzebny własny krój przez
`registerFontkit`. Pakietu `@pdf-lib/fontkit` w tym `node_modules` nie ma; działa fontkit z
instalacji hyperframes, **ale tylko z `subset: false`** (`subset: true` →
`this.subset.encodeStream is not a function`). Gotowy skrypt: `references/pdf-polskie-znaki.mjs`
— PDF A4 z krojem Satoshi, `setTitle`, `setLanguage('pl-PL')`; wynik: `pdftotext` zwraca
„Zażółć gęślą jaźń”, `pdffonts` pokazuje osadzony `CID Type 0C (OT)`. Pełne osadzenie kroju to
~36 kB na krój — przy wielu krojach rozważ `weasyprint` lub `typst` (skill `typst`), które osadzają podzbiór glifów.

Kiedy pdf-lib: dopisanie pieczątki/numeracji do istniejącego PDF (`PDFDocument.load`), wypełnienie
pól formularza (`getForm()`), sklejenie stron, proste dokumenty generowane w Node. Złożony skład
tekstu (akapity, dzielenie wyrazów, tabele) → `typst`/`weasyprint` — pdf-lib nie łamie wierszy.
Kontrola: `pdfinfo`, `pdffonts` (wszystkie kroje osadzone: kolumna `emb` = `yes`), `pdftotext`
(tekst da się wyszukać i skopiować), `verapdf` gdy wymagane PDF/A.

## 6. Wektoryzacja — vtracer

### Pułapka opcji (sprawdzone 01.10.2026)
Opcje są **camelCase** (`filterSpeckle`, `colorPrecision`, `cornerThreshold`, `maxColors`,
`palette`, `simplify`, `optimize`, `preset`, `mode`). Nazwy z CLI vtracera (`filter_speckle`,
`colormode`) są **po cichu ignorowane** — wynik identyczny z domyślnym (wcześniejsza wersja skilla
używała `colormode`, które nic nie robiło). Pełna lista: `node_modules/@visioncortex/vtracer/index.d.ts`.

### Pomiary: logo 512 px (koło, zaokrąglony prostokąt, napis „Nexus”) i jego kopia JPEG q60 256 px
| Wariant | PNG czysty: ścieżki / kolory | JPEG 256 px: ścieżki / kolory |
|---|---|---|
| domyślne `{}` | 9 / 9 | 47 / 46 |
| `preset: 'poster'` | 9 / 9 | 103 / 102 |
| `maxColors: 4, filterSpeckle: 8, simplify: 1.5, optimize: 2` | 4 / 4 | 11 / 4 |
| `palette: [3 kolory marki], filterSpeckle: 8, simplify: 1.5, optimize: 2` | 4 / 3 | 10 / 3 |

Decyzje:
- **Logo/ikona z rastra**: `palette` z dokładnymi kolorami marki — wynik ma wyłącznie te kolory
  (nie 46 odcieni szumu JPEG), mało ścieżek, plik ~3 kB.
- **Mały napis znika** przy `filterSpeckle: 8` na 256 px („Ne us” — litera x usunięta jako plamka).
  Rozwiązanie sprawdzone: wektoryzuj z większego rastra (512 px: 23 ścieżki, napis cały) albo
  zmniejsz `filterSpeckle` do 2 (51 ścieżek, więcej szumu). Najlepiej: napis złóż ponownie krojem
  (SVG `<text>` lub kontury z opentype.js), a wektoryzuj tylko znak graficzny.
- **RMSE nie jest jedyną miarą**: wariant z paletą miał wyższe RMSE (0,063 vs 0,042) przez krawędzie
  bez wygładzania, a jest lepszy jako logo. Oceniaj: liczba kolorów = paleta marki, liczba ścieżek,
  wizualnie w 100 % i 400 %.
- `convertBuffer(bufor, opcje)` → SVG jako tekst; `convertFileSync(wej, wyj, opcje)` wymaga
  **dwóch** ścieżek.
Kontrola: `resvg -w 512 wynik.svg r.png` → `magick compare -metric RMSE oryginal.png r.png null:`
+ oględziny; `grep -c '<path'` i lista kolorów `grep -o '#[0-9a-f]\{6\}' | sort -u`.

## 7. Pozostałe biblioteki (krótko, sprawdzone)

- **Przepis F — `opentype.js`**: `opentype.parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset +
  buf.byteLength))`; `loadSync` jest wycofane i zwraca `undefined`. Satoshi Regular: `unitsPerEm`
  1000, 504 glify, „A” 645 jednostek. Sprawdzenie pokrycia alfabetu przed użyciem kroju:
  `[...'ąćęłńóśźżĄĆĘŁŃÓŚŹŻ'].filter(z => font.charToGlyph(z).index === 0)` → pusta lista = komplet
  (Satoshi: polskie komplet, cyrylica „Привет” — 6/6 brakujących).
- **`paper`**: `paper.setup([w, h])` (tryb bez okna) → ścieżki, `unite/subtract/intersect` na
  kształtach (`a.unite(b)` dwóch kół — sprawdzone) → `project.exportSVG({asString: true})`; ~0,5 s inicjalizacji — grupuj prace w jednym
  procesie.
- **`roughjs`**: `rough.generator().rectangle(…)` zwraca opis (`Drawable`), nie SVG; do SVG —
  `gen.toPaths(drawable)` → `[{d, stroke, fill…}]` i własny `<path d=…>` (sprawdzone). `roughness` 1–2 czytelne, > 3 „bazgroły”.
- **`ag-psd`**: `writePsdBuffer({width, height, children:[…]})` działa (756 B pusty dokument);
  `readPsd` → `Canvas not initialized` dla każdego pliku (brak `node-canvas`). Odczyt PSD → `gimp`.

## 8. Łańcuchy i kontrola końcowa

- **Paleta marki**: kolor klienta → skala OKLCH (przepis B) → audyt par (przepis A) → tokeny CSS
  (`tokeny-projektowe`) → `dembrandt --wcag` na gotowej stronie.
- **Obrazy OG dla wielu wpisów**: jeden proces Node, pętla po tytułach, `og-obraz.mjs` jako baza →
  `oxipng` (skill `kompresja-obrazow`).
- **Logo z rastra klienta**: powiększenie ×2 (`magick -resize 200%`) → vtracer z `palette` →
  napis złożony krojem → `svgo` → kontrola jak w sekcji 6.
- **PDF z danymi**: `pdf-polskie-znaki.mjs` jako baza, kontrola `pdffonts`/`pdftotext`.

## 9. Licencje

MIT: culori, colorjs.io, opentype.js, paper, roughjs, pdf-lib, ag-psd, vtracer (biblioteka);
Apache-2.0: leonardo-contrast-colors, material-color-utilities; MPL-2.0: satori (dotyczy zmian w
kodzie biblioteki, nie generowanych obrazów); resvg-js — MPL-2.0. Kroje: licencja każdego kroju
osobno (Satoshi — Fontshare FFL, `FFL.txt` w katalogu kroju).
