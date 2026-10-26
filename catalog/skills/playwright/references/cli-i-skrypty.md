---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/cli-i-skrypty.md
temat: "Zrzut i PDF z wiersza poleceń, skrypty Node z biblioteką playwright, skrobanie SPA, kontrola PDF"
---

# CLI (zrzut, PDF) i skrypty biblioteki `playwright`

## Kiedy czytać ten plik

Gdy potrzebujesz jednorazowego zrzutu lub PDF bez pisania testu, skryptu Node sterującego przeglądarką (skrobanie strony z JavaScriptem) albo kontroli jakości wygenerowanego PDF.

Sprawdzone 01.10.2026 na danaco-nexus.

## 1. CLI – zadania jednorazowe bez pisania testu

```bash
playwright screenshot URL plik.png                               # Chromium, 1280×720
playwright screenshot --full-page --viewport-size=390,844 URL tel.png
playwright screenshot --device="iPhone 13" URL iphone.png        # silnik z profilu (webkit)
playwright screenshot -b firefox --color-scheme=dark --lang=pl-PL --timezone=Europe/Warsaw URL f.png
playwright screenshot --wait-for-selector='#wykres canvas' URL wykres.png
playwright pdf --paper-format=A4 URL strona.pdf                  # tylko Chromium
```
Czasy na Nexusie: zrzut prostej strony – Chromium ok. 0,4–0,5 s, Firefox 1,1 s, WebKit 1,4 s
(z uruchomieniem silnika). **Kod wyjścia 0 nie gwarantuje pliku** – przy padzie silnika po nawigacji
CLI kończy się sukcesem bez PNG (zaobserwowane przy WebKicie przed naprawą). Zawsze `test -s plik.png`.

Nakładka `/danaco-nexus/danaco-programs/bin/playwright` sama ustawia `PLAYWRIGHT_BROWSERS_PATH` na pełny zestaw
silników, gdy zmienna wskazuje katalog bez Firefoksa.

## 2. Biblioteka w skrypcie Node (bez `@playwright/test`)

Globalny moduł `playwright` jest w `/danaco-nexus/danaco-programs/code/node/lib/node_modules/`. Skrypt ESM nie
korzysta z `NODE_PATH`, więc ładuj go przez `createRequire`:
```js
import { createRequire } from 'node:module';
const require = createRequire('/danaco-nexus/danaco-programs/code/node/lib/node_modules/');
const { chromium, firefox, webkit } = require('playwright');
```
Wzorzec skrobania treści generowanej przez JS (SPA, hydratacja):
```js
const browser = await chromium.launch();
const ctx = await browser.newContext({ locale: 'pl-PL', userAgent: 'DanacoAudyt/1.0' });
const page = await ctx.newPage();
await page.route('**/*.{png,jpg,jpeg,webp,woff2}', (r) => r.abort());  // szybciej, mniej transferu
await page.goto(url, { waitUntil: 'domcontentloaded' });
await page.getByRole('table').first().waitFor();                       // czekaj na DANE, nie na sieć
const wiersze = await page.getByRole('row').evaluateAll((rs) =>
  rs.map((r) => [...r.querySelectorAll('th,td')].map((c) => c.innerText.trim())));
await browser.close();
```
`waitUntil: 'networkidle'` bywa zawodne na stronach z długimi połączeniami (analityka, websockety,
SSE) – zamiast tego czekaj na konkretny element z danymi. Przy wielu stronach używaj JEDNEJ
przeglądarki i nowych kontekstów (start silnika to ~50–400 ms, kontekst – kilka ms).
Skrobanie cudzych serwisów: szanuj `robots.txt`, limituj tempo, nie omijaj logowania.

## 3. Skrypty pakietu

| Skrypt | Do czego | Sprawdzone |
|---|---|---|
| `scripts/przeglad-responsywny.mjs URL [--katalog D] [--szerokosci 360,768,1280] [--przegladarki chromium,firefox,webkit] [--pelna]` | zrzuty + automatyczne wykrywanie: poziomy overflow (z nazwą winnego elementu), błędy konsoli/JS, HTTP ≥ 400, nieudane żądania, obrazy bez wymiarów, cele dotyku < 24 px | 36 usterek → 0 po poprawkach, 9 przebiegów w 8,3 s (przykład 03) |
| `scripts/pdf-z-strony.mjs URL wynik.pdf [--format A4] [--margines 15mm] [--poziomo] [--czekaj-na SEL] [--stopka] [--tlo]` | PDF z `@media print`, czekaniem na fonty i dane, stopką „strona X z Y” | oferta 79 pozycji → 3 strony A4, nagłówek tabeli powtórzony, fonty osadzone, przycisk `.nie-drukuj` ukryty, 0,55 s |
| `scripts/przygotuj-projekt.sh KATALOG [--bez-szablonu]` | lokalny `@playwright/test` w wersji globalnej + szablon configu i testu dymnego | 0,9 s |
| `scripts/kontrola-e2e.sh KATALOG [--flaky-blokuje] [args]` | uruchomienie, podsumowanie JSON, kody 0/1/2/3 | przykłady 01 i 02 |

## 4. PDF – kontrola jakości wyniku

```bash
pdfinfo wynik.pdf | grep -E 'Pages|Page size'      # liczba stron, A4 = 594.96 x 841.92 pts
pdffonts wynik.pdf                                 # „emb yes” przy każdym foncie; brak = ryzyko podmiany
pdftotext -l 1 wynik.pdf - | head                  # polskie znaki, stopka, brak elementów ekranowych
```
CSS druku, który robi różnicę: `@page { size: A4; margin: 15mm }`, `thead { display: table-header-group }`
(nagłówek tabeli na każdej stronie), `tr, figure { break-inside: avoid }`, `h2 { break-after: avoid }`,
`.nie-drukuj { display: none }` w `@media print`. Gdy potrzebny jest skład typograficzny (przypisy,
żywe paginy, spis treści z numerami stron) – `pagedjs-cli`/`vivliostyle`/`weasyprint`, nie Playwright.

## 5. Serwer MCP przeglądarki

Agent może sterować przeglądarką interaktywnie przez `playwright mcp --headless --isolated
--output-dir KATALOG --browser=chromium` (skill `playwright-mcp`). Do powtarzalnych kontroli lepszy
jest test lub skrypt z tego pakietu – da się go uruchomić ponownie i wpiąć w CI.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/cli-i-skrypty.md`
