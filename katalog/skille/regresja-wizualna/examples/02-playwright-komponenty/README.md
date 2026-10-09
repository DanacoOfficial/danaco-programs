# Przykład 02: Playwright `toHaveScreenshot` – strona, sekcja, stany przycisku

**Zadanie.** Te same zrzuty co w przykładzie 01, ale w zestawie testów Playwright: stały czas
(`page.clock`), maska losowego licznika, wzorce per silnik (Chromium, Pixel 7), stany `hover`/`focus`.

**Pliki.** `playwright.config.mjs` (`snapshotPathTemplate` → `tests/__wzorce__/{projekt}/{nazwa}`,
`animations: 'disabled'`, `caret: 'hide'`, `scale: 'css'`, `maxDiffPixelRatio: 0`, `threshold: 0.2`,
`webServer` z `python3 -u`), `tests/wyglad.spec.mjs` (3 testy).

**Polecenia (sprawdzone 02.10.2026, Playwright 1.63).**
```bash
R=/danaco-nexus/danaco-programs/katalog/skille/regresja-wizualna/examples/02-playwright-komponenty
W=$TMPDIR/pwv && mkdir -p $W && cp -a $R/. $W/
/danaco-nexus/danaco-programs/katalog/skille/playwright/scripts/przygotuj-projekt.sh $W --bez-szablonu
cd $W && node_modules/.bin/playwright test --update-snapshots      # 8 wzorców, 1,8 s
node_modules/.bin/playwright test                                   # ×3: 6 passed (0,9 s)
sed -i 's/border-radius:6px;background:#1a2b6d/border-radius:8px;background:#1a2b6d/' strona/styl.css
node_modules/.bin/playwright test --reporter=line
```

**Wyniki.** Wzorce: `tests/__wzorce__/chromium/{strona,karty,przycisk-hover,przycisk-fokus}.png` + to samo
dla `telefon`. Trzy przebiegi bez zmian – 6/6 zielonych. Zmiana promienia przycisku 6 → 8 px:
```
2 failed (przycisk: najechanie i fokus – chromium, telefon)
  6 pixels (ratio 0.01 of all image pixels) are different.
4 passed (cała strona, karty ofert)
```
**Lekcja – wygładzanie krawędzi.** Zrzuty sekcji i strony NIE wykryły zmiany promienia, bo porównanie
(pixelmatch w Playwright i reg-cli) pomija piksele wygładzania; zmiana objęła tylko je (bezpośrednie
porównanie: `magick compare -metric AE` → 216 px, `odiff` → 159 px, `odiff --antialiasing` → identyczne).
Zrzut samego elementu wykrył 6 „twardych” pikseli. Dla komponentów marki: zrzuty elementów, a
w porównaniu katalogów `porownaj-katalogi.sh --scisle` (oznacza takie pliki jako „subtelna”).
