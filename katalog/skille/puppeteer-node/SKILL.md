---
name: puppeteer-node
description: "Uruchamia własne skrypty Node sterujące Chrome for Testing przez puppeteer-core 25 (nakładka ustawia NODE_PATH i PUPPETEER_EXECUTABLE_PATH): otwieranie stron, czekanie na elementy, klikanie i wypełnianie formularzy, odczyt treści po wykonaniu JavaScript, zrzuty i PDF, przechwytywanie żądań sieci. Używaj zawsze, gdy zadanie wymaga skryptu automatyzacji przeglądarki w JavaScript, kilku kroków na stronie przed zrzutem albo odczytem, skrobania strony renderowanej skryptem albo wpięcia przeglądarki w potok Node, także gdy użytkownik nie wymienia Puppeteera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1098
  program: puppeteer-node
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "puppeteer-core 25.12.0"
---

# puppeteer-node — skrypty Node sterujące Chrome

`puppeteer-node` to zwykły `node` (26.8) uruchomiony przez nakładkę, która ustawia dwie zmienne:
`NODE_PATH` na globalne `node_modules` z `puppeteer-core` 25.12.0 oraz `PUPPETEER_EXECUTABLE_PATH`
na Chrome for Testing 153 z katalogu programów. Dzięki temu skrypt nie potrzebuje `npm install`
ani pobierania przeglądarki.

## Kiedy puppeteer-node, a kiedy inny program

- **puppeteer-node** — własny skrypt z kilkoma krokami: logowanie, klikanie, czekanie na element,
  odczyt danych, przechwycenie żądań, potem zrzut lub PDF.
- **shot-scraper** — zrzut, seria zrzutów, PDF albo wartość z JS bez pisania skryptu.
- **chrome** — jeden zrzut, PDF albo DOM jednym poleceniem.
- **playwright** — testy end-to-end z asercjami, wiele przeglądarek, raporty.
- **playwright-mcp**, **chrome-debug** — przeglądarka sterowana przez agenta narzędziami MCP.

## Zasady pracy

1. **Skrypt jako CommonJS (`.cjs`, `require`).** `NODE_PATH` działa tylko dla `require`; `import`
   w pliku `.mjs` kończy się `ERR_MODULE_NOT_FOUND`. W kodzie ESM użyj
   `createRequire(import.meta.url)` i dopiero nim wczytaj `puppeteer-core`.
2. **`executablePath: process.env.PUPPETEER_EXECUTABLE_PATH` w `launch()`.** puppeteer-core sam tej
   zmiennej nie czyta; bez niej kończy się błędem `An executablePath or channel must be specified`.
3. **`args: ['--no-sandbox']` i `env -u DISPLAY`.** Tryb bez okna jest domyślny, piaskownica nie
   działa pod rootem, a odziedziczony `DISPLAY` potrafi zablokować renderowanie bez błędu.
4. **`browser.close()` w `finally`.** Wyjątek bez zamknięcia zostawia procesy Chrome w tle.
5. **Czekaj na stan, nie na czas:** `waitForSelector`, `waitForResponse`,
   `goto(…, { waitUntil: 'networkidle0' })` zamiast `setTimeout`.
6. **Krótki `TMPDIR`.** Chrome pada przy ścieżce katalogu tymczasowego dłuższej niż około 100 znaków;
   dla takiego uruchomienia ustaw `TMPDIR=/tmp`.

## Przepisy

Skrypt paczki: odczyt elementu dodanego przez JavaScript, PNG całej strony i PDF A4:

```bash przepis
printf '<html lang="pl"><head><title>Oferta</title></head><body><h1>Kawa</h1><script>document.body.insertAdjacentHTML("beforeend","<p id=cena>39 zł</p>")</script></body></html>\n' > strona.html
env -u DISPLAY puppeteer-node "$SKILL_DIR/scripts/strona-zrzut.cjs" "file://$PWD/strona.html" '#cena' strona.png strona.pdf
python3 -c 'import struct; print("png", *struct.unpack(">II", open("strona.png", "rb").read(24)[16:24]))'
head -c 5 strona.pdf; echo
# oczekiwane: tytuł: Oferta
# oczekiwane: tekst: 39 zł
# oczekiwane: png 1280 800
# oczekiwane: %PDF-
```

Element, który się nie pojawia, i brak `executablePath` — oba kończą się czytelnym błędem:

```bash przepis
printf '<html><body><h1>Kawa</h1></body></html>\n' > strona.html
env -u DISPLAY puppeteer-node "$SKILL_DIR/scripts/strona-zrzut.cjs" "file://$PWD/strona.html" '#brak' 2>&1 || echo "kod $?"
puppeteer-node -e "require('puppeteer-core').launch({ args: ['--no-sandbox'] }).catch((e) => console.log(e.message))"
# oczekiwane: Waiting for selector `#brak` failed
# oczekiwane: kod 1
# oczekiwane: An `executablePath` or `channel` must be specified
```

ESM: `import` nie widzi pakietu, `createRequire` tak; formularz wypełniony i wysłany w skrypcie:

```bash przepis
printf 'import p from "puppeteer-core";\n' > zle.mjs
puppeteer-node zle.mjs > zle.txt 2>&1 || true
grep -m1 -o ERR_MODULE_NOT_FOUND zle.txt
env -u DISPLAY puppeteer-node "$SKILL_DIR/scripts/formularz-esm.mjs" biuro@example.com
# oczekiwane: ERR_MODULE_NOT_FOUND
# oczekiwane: wysłano: biuro@example.com
```

## Najczęściej używane wywołania API

| Wywołanie | Działanie |
|---|---|
| `puppeteer.launch({ executablePath, args })` | start przeglądarki |
| `page.setViewport({ width, height, deviceScaleFactor })` | rozmiar okna i gęstość |
| `page.goto(url, { waitUntil: 'networkidle0' })` | otwarcie strony, odpowiedź HTTP jako wynik |
| `page.setContent(html)` | strona z ciągu znaków (testy, szablony) |
| `page.waitForSelector(sel)`, `page.waitForResponse(fn)` | czekanie na element albo żądanie |
| `page.type(sel, tekst)`, `page.click(sel)`, `page.select(sel, wartość)` | interakcja |
| `page.$eval(sel, fn)`, `page.$$eval(sel, fn)`, `page.evaluate(fn)` | odczyt z DOM |
| `page.screenshot({ path, fullPage })`, `page.pdf({ path, format })` | zrzut, PDF |
| `page.setRequestInterception(true)` + `page.on('request')` | blokowanie lub podmiana żądań |

Logowanie z ciasteczkami, przechwytywanie sieci, skrobanie wielu stron i obsługa błędów:
`references/wzorce-skryptow.md`.

## Pułapki

- `page.goto` na stronę z błędem HTTP nie rzuca wyjątku — sprawdź `odpowiedz.ok()` (robi to skrypt
  paczki), inaczej zrzut pokaże stronę 404.
- `networkidle0` nie kończy się na stronach z ciągłym odpytywaniem; użyj `waitForSelector`.
- Wartość z `page.evaluate` musi dać się zserializować; elementów DOM nie da się zwrócić do Node.
- Uruchomienie bez `-u DISPLAY` w powłoce z ustawionym `DISPLAY` potrafi zawiesić renderowanie.

## Weryfikacja wyniku

Kod wyjścia 0, pliki PNG i PDF o oczekiwanych wymiarach i nagłówku, odczytane wartości wypisane
na stdout, brak procesów `chrome` po zakończeniu (`ps` z filtrem na katalog `web/chrome`).

## Pliki paczki

- `scripts/strona-zrzut.cjs` — otwiera adres, czeka na selektor, wypisuje tytuł i tekst, zapisuje PNG
  i PDF, kod 1 przy błędzie HTTP albo braku elementu; punkt wyjścia do własnych skryptów.
- `scripts/formularz-esm.mjs` — wzór skryptu ESM z `createRequire`: wypełnia pole i wysyła formularz;
  skopiuj, gdy projekt jest w ESM.
- `references/wzorce-skryptow.md` — czytaj, gdy skrypt ma logować się do serwisu, przechwytywać
  albo blokować żądania, przechodzić po wielu stronach lub zapisywać dane do pliku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `puppeteer-node` · danaco-id-1098 · plik `SKILL.md`
