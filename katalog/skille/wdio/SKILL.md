---
name: wdio
description: "Uruchamia testy end-to-end WebdriverIO 9.32 przez protokół WebDriver: runner wdio run z Mocha i reporterem spec dla stron i PWA w Chrome for Testing, aplikacji Tauri (z tauri-driver) i mobilnych (z Appium) oraz biblioteka remote() do jednorazowych skryptów. Uczy stabilnych testów: selektory data-testid i aria, asercje czekające zamiast getText i pause, zrzut przy porażce, równoległość maxInstances, diagnoza testów niestabilnych. Używaj zawsze, gdy pada „test e2e WebdriverIO”, „wdio”, „Selenium”, „WebDriver”, „test formularza w przeglądarce”, „test aplikacji Tauri lub Electron”, także gdy użytkownik nie wymienia wdio. Nowy projekt bez wymogu WebDriver to playwright, sam sterownik okna Tauri tauri-driver, Android appium."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1060
  program: wdio
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "9.32.0"
---

# wdio

WebdriverIO steruje prawdziwą przeglądarką albo aplikacją przez osobny proces sterownika
(chromedriver, WebKitWebDriver przez tauri-driver, Appium) protokołem WebDriver. Ma dwie warstwy:
runner `wdio run` (projekt testów, Mocha, raporty, równoległość, haki) i bibliotekę `remote()`
(to samo API w zwykłym skrypcie Node).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `wdio` → `/danaco-nexus/danaco-programs/bin/wdio` → `web/webdriverio/srodowisko/node_modules/.bin/wdio` |
| wersja | 9.32.0 |
| moduły | w środowisku globalnym: `@wdio/cli`, `webdriverio`, `@wdio/local-runner`, `@wdio/mocha-framework`, `@wdio/spec-reporter`, `@wdio/dot-reporter`, `@wdio/globals`, `@wdio/xvfb` |
| sterownik | `/danaco-nexus/danaco-programs/web/webdriverio/program/chromedriver` — ChromeDriver 153.0.8010.36 |
| przeglądarka | `readlink -f /danaco-nexus/danaco-programs/bin/chrome` → Chrome for Testing 153.0.8010.36 (wersja główna zgodna ze sterownikiem) |

Uruchamiaj z `env -u DISPLAY`, Chrome z `--headless=new --no-sandbox`, a w konfiguracji
`autoXvfb: false` — bez tego wdio przy braku ekranu opakowuje workera w Xvfb i pada
(`write EINVAL … local-runner`). Sterownik podawaj jawnie (`wdio:chromedriverOptions.binary`),
inaczej wdio próbuje go pobrać z sieci. Kreator `wdio config` jest interaktywny — konfigurację
kopiuj z `assets/projekt/wdio.conf.mjs`. Strony testowe serwuj tylko na 127.0.0.1
(`scripts/serwuj-katalog.sh`).

Kiedy co innego: nowy projekt e2e bez wymogu WebDriver — `playwright` (szybszy, ślad, trzy
silniki); okno aplikacji Tauri — `tauri-driver` jako serwer dla wdio; Android i iOS — `appium`;
sam zrzut strony — `playwright screenshot`; wydajność — `lighthouse`, `sitespeed.io`.

## Przepisy

`assets/projekt/` to gotowy projekt: `formularz.html` (e-mail `required`, ilość, przycisk
`data-testid="zamow"`, komunikat „Przetwarzanie…”, po 800 ms „Zamówiono N szt.”),
`wdio.conf.mjs`, `test/zamowienie.e2e.mjs`, antywzorzec `zly.e2e.mjs` i `skrypt-remote.cjs`.

### Projekt testów: ścieżka krytyczna i walidacja

```bash przepis
cp -a $SKILL_DIR/assets/projekt/. . && mkdir -p bledy
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh .); trap "kill $PID" EXIT
BAZA=http://127.0.0.1:$PORT env -u DISPLAY wdio run wdio.conf.mjs 2>&1 | grep -E 'składa zamówienie|passing'
# oczekiwane: składa zamówienie i pokazuje potwierdzenie
# oczekiwane: 2 passing
```

Test czeka na stan asercją `await expect($('#komunikat')).toHaveText('Zamówiono 3 szt.')`
(ponawia do `waitforTimeout`), a walidację HTML5 czyta przez `validity.valid`, bo nie ma jej
w DOM jako tekstu. Pliki `.mjs` nie importują `@wdio/globals`: runner wstrzykuje `browser`, `$`,
`$$`, `expect`, a ESM i tak nie czyta `NODE_PATH`. Kod 1 przy choćby jednej porażce.

### Antywzorzec: odczyt bez czekania i zrzut przy porażce

```bash przepis
cp -a $SKILL_DIR/assets/projekt/. . && mkdir -p bledy
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh .); trap "kill $PID" EXIT
BAZA=http://127.0.0.1:$PORT env -u DISPLAY wdio run wdio.conf.mjs --spec zly.e2e.mjs > z.log 2>&1 || echo "kod=$?"
grep -m1 -o 'Received: "Przetwarzanie…"' z.log; ls bledy
# oczekiwane: kod=1
# oczekiwane: Received: "Przetwarzanie…"
# oczekiwane: odczytuje_komunikat_od_razu
```

`getText()` zwraca stan z tej chwili, a `expect(element).toHaveText()` czeka. Ta sama zasada dla
`toBeDisplayed`, `toHaveValue`, `toHaveAttribute`, `toHaveUrl`, `toBeClickable`; warunek nietypowy:
`browser.waitUntil(async () => …, { timeout: 5000, timeoutMsg: 'opis' })`. Hak `afterTest`
z konfiguracji zapisuje zrzut porażki do `bledy/`.

### Skrypt bez runnera: `remote()`

```bash przepis
cp -a $SKILL_DIR/assets/projekt/. .
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh .); trap "kill $PID" EXIT
env -u DISPLAY NODE_PATH=/danaco-nexus/danaco-programs/web/webdriverio/srodowisko/node_modules node skrypt-remote.cjs http://127.0.0.1:$PORT/formularz.html
file po.png
# oczekiwane: Zamówiono 1 szt.
# oczekiwane: PNG image data
```

CommonJS (`require`) czyta `NODE_PATH`, więc skrypt nie potrzebuje `node_modules` w katalogu.
`deleteSession()` w `finally` zamyka Chrome i sterownik także po błędzie.

## Dobry test e2e

1. Testuje zachowanie widoczne dla użytkownika, nie klasy CSS ani strukturę DOM.
2. Selektory: `[data-testid="…"]` → `aria/Nazwa` (rola i nazwa dostępna, sprawdza też dostępność)
   → celowe `#id` → `button=Zamów` (dokładny tekst elementu; samo `*=Zam` szuka tylko w `<a>`) →
   XPath tylko w ostateczności. Shadow DOM: `$('>>>.wewnatrz')`.
3. Czekanie na stan, nie na czas; `browser.pause()` to za długo albo za krótko.
4. Niezależność: `beforeEach` przygotowuje stan, dane unikalne per test; test musi przejść sam
   (`--spec plik`) i w zestawie.
5. Mało, na ścieżkach krytycznych (logowanie, koszyk, zamówienie); walidację testuj niżej.
6. Równoległość działa na poziomie plików: 4 pliki po 3 testy — `maxInstances: 1` 17,3 s,
   `maxInstances: 4` 4,8 s (pomiar 02.10.2026); każda instancja to osobny Chrome, na
   współdzielonym serwerze 2–4.
7. Test niestabilny diagnozuj (czy asercja czeka, zależność od innego testu, animacje, sieć
   zewnętrzna), zanim włączysz `mochaOpts.retries` — ponawianie ukrywa wyścigi.

Inne cele: Tauri — capabilities `tauri:options.application`, port mostu `tauri-driver`, bez
`browserName`; Android i iOS — Appium; widok telefonu strony —
`'goog:chromeOptions': { mobileEmulation: { deviceName: 'Pixel 7' } }`.

## Pliki paczki

- `assets/projekt/wdio.conf.mjs` — konfiguracja do skopiowania (Chrome serwera, sterownik,
  `autoXvfb: false`, `baseUrl` ze zmiennej `BAZA`, zrzut w `afterTest`).
- `assets/projekt/test/zamowienie.e2e.mjs` — wzorzec testu ścieżki krytycznej i walidacji.
- `assets/projekt/zly.e2e.mjs` — antywzorzec odczytu bez czekania, do pokazania różnicy.
- `assets/projekt/skrypt-remote.cjs` — wzorzec jednorazowego skryptu `remote()` z `finally`.
- `assets/projekt/formularz.html` — strona próbna z opóźnionym komunikatem.
- `scripts/serwuj-katalog.sh` — serwer statyczny na 127.0.0.1 i wolnym porcie; zwraca port i PID.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `write EINVAL … local-runner`, `FAILED (1 retries)` | automatyczne Xvfb przy braku ekranu | `autoXvfb: false` |
| `Cannot find package '@wdio/globals'` | import w ESM, który nie czyta `NODE_PATH` | usuń import albo dowiąż `node_modules` środowiska |
| `Failed downloading chromedriver` | brak `wdio:chromedriverOptions.binary` | lokalny sterownik |
| `session not created` | Chrome i chromedriver w innych wersjach głównych | porównaj `--version` obu |
| `Received: "Przetwarzanie…"` | `getText()` bez czekania | `await expect(el).toHaveText()` |
| `still not displayed after 5000ms` | zły selektor, ramka, Shadow DOM | `browser.getPageSource()`, `switchFrame`, `>>>` |
| procesy Chrome zostają po skrypcie | brak `deleteSession()` w gałęzi błędu | `try/finally` |
| `Failed to match capabilities` przy Tauri | `browserName` w capabilities | usuń `browserName` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wdio` · danaco-id-1060 · plik `SKILL.md`
