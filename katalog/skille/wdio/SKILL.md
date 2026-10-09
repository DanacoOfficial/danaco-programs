---
name: wdio
description: "WebdriverIO 9.32 — testy end-to-end stron, PWA i aplikacji desktopowych (Tauri, Electron) przez protokół WebDriver: pełny runner `wdio run` z Mocha i reporterem spec (działa od 02.10.2026, wymaga `autoXvfb: false`) oraz biblioteka `remote()` do skryptów; lokalny chromedriver 153 zgodny z Chrome for Testing. Uczy pisać stabilne testy: selektory odporne na zmiany (data-testid, role), asercje z automatycznym czekaniem zamiast `getText` i `pause`, izolacja testów, zrzut ekranu przy porażce, równoległość `maxInstances`, diagnoza niestabilnych testów. Sięgaj, gdy pada: test e2e, WebdriverIO, wdio, test formularza w przeglądarce, Selenium, WebDriver, test aplikacji Tauri lub Electron, automatyzacja przeglądarki protokołem WebDriver."
---

# WebdriverIO (wdio) — testy e2e przez WebDriver

## 1. Do czego służy i kiedy sięgać

WebdriverIO steruje prawdziwą przeglądarką przez osobny proces sterownika (chromedriver,
WebKitWebDriver, Appium) protokołem WebDriver. Ma dwie warstwy:

- **runner `wdio run`** — projekt testów (`*.e2e.mjs`), Mocha, raporty, równoległość, haki;
- **biblioteka `remote()`** — to samo API w zwykłym skrypcie Node.js (zrzut, klik, odczyt).

| Zadanie | Wybór |
|---|---|
| zestaw testów e2e strony lub PWA, protokół WebDriver/Selenium wymagany przez klienta | **wdio run** |
| aplikacja Tauri / Electron / mobilna (ten sam kod testu, inne capabilities) | **wdio** + `tauri-driver` / `appium` |
| jednorazowy skrypt: zaloguj, kliknij, zrzut | `remote()` (§5.6) |
| nowy projekt e2e bez wymogu WebDriver | `playwright` (szybszy, wbudowane śledzenie) |
| sam zrzut strony bez interakcji | `chrome --headless=new --screenshot` |
| wydajność strony | `lighthouse`, `sitespeed.io` |

## 2. Na serwerze (sprawdzone 01–02.10.2026)

| Element | Stan |
|---|---|
| `wdio --version` | `9.32.0` (nakładka `/danaco-nexus/danaco-programs/bin/wdio`) |
| Środowisko | `/danaco-nexus/danaco-programs/web/webdriverio/srodowisko/node_modules`: `@wdio/cli`, `webdriverio`, **od 02.10.2026 także** `@wdio/local-runner`, `@wdio/mocha-framework`, `@wdio/spec-reporter` (wcześniej `wdio run` kończył się `Couldn't find plugin "local" runner`) |
| Sterownik | `/danaco-nexus/danaco-programs/web/webdriverio/program/chromedriver` — `ChromeDriver 153.0.8010.36` |
| Przeglądarka | `readlink -f /danaco-nexus/danaco-programs/bin/chrome` → Chrome for Testing 153.0.8010.36 (wersja główna musi się zgadzać ze sterownikiem) |
| Konta | `wdio run` sprawdzony na kontach admin i agent |

Zawsze `env -u DISPLAY` (nie używaj współdzielonego ekranu) i flagi Chrome
`--headless=new --no-sandbox`. Strony testowe serwuj na `127.0.0.1` z portu ze swojego zakresu.

## 3. Co odróżnia dobry test e2e od kruchego

1. **Testuje zachowanie widoczne dla użytkownika** („po zamówieniu widać potwierdzenie”), nie
   szczegóły implementacji (klasy CSS, kolejność elementów w DOM).
2. **Selektory stabilne**: `[data-testid="zamow"]`, `aria/Zamów` (rola i nazwa dostępna),
   `#id` nadany celowo. Unikaj długich ścieżek CSS i XPath po strukturze (`div > div:nth-child(3)`)
   — pękają przy każdej zmianie układu.
3. **Czekanie na stan, nie na czas**: asercje `await expect(el).toHaveText(…)` same ponawiają
   sprawdzenie do `waitforTimeout`. `browser.pause(2000)` to albo za długo (wolne testy), albo
   za krótko (losowe porażki).
4. **Niezależność**: każdy test sam przygotowuje stan (`beforeEach` z `browser.url`, dane przez
   API), kolejność uruchamiania nie ma znaczenia — warunek równoległości.
5. **Porażka da się zdiagnozować bez ponownego uruchomienia**: komunikat asercji z oczekiwaną
   i otrzymaną wartością + zrzut ekranu z haka `afterTest`.
6. **Mało, ale na ścieżkach krytycznych**: logowanie, koszyk, zamówienie, płatność. Szczegóły
   walidacji testuj niżej (testy jednostkowe/API) — są szybsze i stabilniejsze.

## 4. Konfiguracja projektu (sprawdzona)

```js
// wdio.conf.mjs
import { execSync } from 'node:child_process';
const CHROME = execSync('readlink -f /danaco-nexus/danaco-programs/bin/chrome').toString().trim();
export const config = {
  runner: 'local',
  autoXvfb: false,                       // bez tego przy braku DISPLAY worker pada: write EINVAL
  specs: ['./test/specs/**/*.e2e.mjs'],
  maxInstances: 4,
  capabilities: [{
    browserName: 'chrome',
    'goog:chromeOptions': { binary: CHROME, args: ['--headless=new', '--no-sandbox', '--window-size=1280,900'] },
    'wdio:chromedriverOptions': { binary: '/danaco-nexus/danaco-programs/web/webdriverio/program/chromedriver' },
  }],
  baseUrl: 'http://127.0.0.1:17010',
  logLevel: 'warn',
  waitforTimeout: 5000,
  framework: 'mocha',
  reporters: ['spec'],
  mochaOpts: { timeout: 60000 },
  afterTest: async (test, ctx, { passed }) => {
    if (!passed) await browser.saveScreenshot('./bledy/' + test.title.replace(/\W+/g, '_') + '.png');
  },
};
```

Uruchomienie: `mkdir -p bledy && env -u DISPLAY wdio run wdio.conf.mjs` (kod wyjścia 1, gdy
choć jeden test zawiódł; 0 — wszystkie przeszły).

- **`autoXvfb: false` jest konieczne.** WebdriverIO 9 przy braku `DISPLAY` sam opakowuje proces
  testowy w Xvfb; tu kończy się to `Error: write EINVAL … local-runner/build/run.js` i
  `FAILED (1 retries)` bez uruchomienia żadnego testu (sprawdzone). Chrome i tak działa bez ekranu.
- **Import `@wdio/globals` w plikach `.mjs`** wymaga `node_modules` w projekcie — ESM nie czyta
  `NODE_PATH` (`ERR_MODULE_NOT_FOUND: Cannot find package '@wdio/globals'`). Dwie drogi
  (obie sprawdzone): pomiń import (runner wstrzykuje `browser`, `$`, `$$`, `expect` jako
  zmienne globalne) albo `ln -s /danaco-nexus/danaco-programs/web/webdriverio/srodowisko/node_modules node_modules`.
- Chromedriver zawsze jawnie (`wdio:chromedriverOptions.binary`) — bez tego wdio próbuje pobrać
  sterownik z sieci i dopasować wersję sam.

## 5. Przepisy (sprawdzone 02.10.2026)

Strona `formularz.html`: pole e-mail (`required`), ilość (1–10), przycisk
`data-testid="zamow"`; po wysłaniu komunikat „Przetwarzanie…”, po 800 ms „Zamówiono N szt.”.

### 5.1 Test ścieżki krytycznej

```js
describe('Formularz zamówienia', () => {
  beforeEach(async () => { await browser.url('/formularz.html'); });

  it('składa zamówienie i pokazuje potwierdzenie', async () => {
    await $('#email').setValue('jan@example.com');
    await $('#ilosc').setValue('3');                       // setValue czyści pole przed wpisaniem
    await $('[data-testid="zamow"]').click();
    await expect($('#komunikat')).toHaveText('Zamówiono 3 szt.');   // czeka do 5 s
  });

  it('nie wysyła bez e-maila (walidacja HTML5)', async () => {
    await $('[data-testid="zamow"]').click();
    expect(await browser.execute(() => document.getElementById('email').validity.valid)).toBe(false);
    await expect($('#komunikat')).toHaveText('');
  });
});
```

Wynik: `✓ składa zamówienie…`, `✓ nie wysyła bez e-maila…`, `2 passing (3.1s)`.
Walidacji HTML5 nie widać w DOM jako tekstu — stan pola czyta się przez `validity`.

### 5.2 Antywzorzec: odczyt bez czekania

```js
await $('[data-testid="zamow"]').click();
expect(await $('#komunikat').getText()).toBe('Zamówiono 1 szt.');
// Expected: "Zamówiono 1 szt."   Received: "Przetwarzanie…"
```

`getText()` zwraca stan z tej chwili; `expect(element).toHaveText()` ponawia aż do skutku lub
limitu. Ta sama zasada dla `toBeDisplayed`, `toHaveValue`, `toHaveAttribute`, `toHaveUrl`,
`toBeClickable`. Jeśli warunek jest nietypowy: `await browser.waitUntil(async () => …,
{ timeout: 5000, timeoutMsg: 'opis' })`.

### 5.3 Porażka z diagnozą

Test celowo błędny (`toHaveText('Zamówiono 99 szt.', { wait: 2000 })`) dał:
`Expected: "Zamówiono 99 szt."  Received: "Zamówiono 1 szt."`, linię w pliku testu
i zrzut `bledy/celowo_b_dny_oczekuje_z_ego_tekstu.png` z haka `afterTest`. Opcja `wait`
w asercji skraca lub wydłuża czekanie dla jednego sprawdzenia.

### 5.4 Równoległość

4 pliki testów po 3 testy: `maxInstances: 1` → **17,3 s**, `maxInstances: 4` → **4,8 s**.
Każda instancja to osobny Chrome (kilkaset MB RAM) — na współdzielonym serwerze 2–4.
Równoległość działa na poziomie plików: rozdzielaj testy na pliki według obszaru (koszyk,
konto, wyszukiwarka). `--spec ścieżka` uruchamia jeden plik, `--mochaOpts.grep 'zamówienie'`
— testy pasujące do nazwy.

### 5.5 Niestabilne testy (flaky) — diagnoza zamiast ponawiania

Kolejność sprawdzania: (1) czy asercja czeka (§5.2); (2) czy test zależy od danych innego
testu lub kolejności (uruchom sam przez `--spec`); (3) animacje i opóźnienia — czekaj na stan
końcowy elementu, nie na pojawienie się; (4) dane z sieci zewnętrznej — zastąp atrapą lub
własnym serwerem. Ponawianie (`mochaOpts.retries`, `specFileRetries`) tylko jako tymczasowe
obejście, z zapisem w raporcie, który test się powtórzył — ukrywa prawdziwe błędy wyścigu.

### 5.6 Skrypt z `remote()` (bez runnera)

```js
const { remote } = require('webdriverio');
const CHROME = require('child_process').execSync('readlink -f /danaco-nexus/danaco-programs/bin/chrome').toString().trim();
(async () => {
  const browser = await remote({ logLevel: 'warn', capabilities: { browserName: 'chrome',
    'goog:chromeOptions': { binary: CHROME, args: ['--headless=new', '--no-sandbox'] },
    'wdio:chromedriverOptions': { binary: '/danaco-nexus/danaco-programs/web/webdriverio/program/chromedriver' } } });
  try {
    await browser.url('http://127.0.0.1:17010/formularz.html');
    await browser.$('#email').setValue('jan@example.com');
    await browser.$('[data-testid="zamow"]').click();
    await browser.$('#komunikat').waitUntil(async function () { return (await this.getText()).startsWith('Zamówiono'); });
    await browser.saveScreenshot('po.png');
  } finally { await browser.deleteSession(); }          // zawsze zamknij Chrome i sterownik
})();
```

Uruchomienie: `env -u DISPLAY NODE_PATH=/danaco-nexus/danaco-programs/web/webdriverio/srodowisko/node_modules node skrypt.js`
(CommonJS `require` czyta `NODE_PATH`). Sprawdzony skrypt z `proby/test-remote-B.js`:
tytuł strony, klik, odczyt „Zapisano”, zamknięcie sesji — 0,6 s.

Z ręcznie uruchomionym sterownikiem (`chromedriver --port=17020 &`, potem w `remote()`
`hostname: '127.0.0.1', port: 17020`) — gdy kilka skryptów ma używać jednego sterownika;
`curl -s http://127.0.0.1:17020/status` zwraca `"ready":true`. Po pracy zatrzymaj go po PID.

### 5.7 Inne cele niż Chrome

- **Tauri** — `tauri-driver` jako serwer WebDriver, capabilities `tauri:options.application`
  (skill `tauri-driver`).
- **Android/iOS** — Appium (skill `appium`); API testu (`$`, `click`, `expect`) bez zmian.
- **Widok mobilny strony** — `'goog:chromeOptions': { mobileEmulation: { deviceName: 'Pixel 7' } }`
  (bez Appium).

## 6. Selektory — ściąga

| Selektor | Kiedy |
|---|---|
| `$('[data-testid="zamow"]')` | najlepszy: kontrakt między testem a kodem |
| `$('aria/Zamów')` | po nazwie dostępnej (etykieta, tekst przycisku) — sprawdza też dostępność |
| `$('#email')` | celowo nadane `id` |
| `$('button=Zamów')`, `$('button*=Zam')` | dokładny / częściowy tekst elementu danego typu (sam `*=Zam` szuka tylko w linkach `<a>` — sprawdzone: na przycisku nie znajduje) |
| `$$('.produkt')` | lista elementów (`for await` / `.length`) |
| `$('>>>.wewnatrz')` | wnętrze Shadow DOM |
| XPath po strukturze | tylko gdy nic innego nie istnieje |

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `write EINVAL … local-runner/build/run.js`, `FAILED (1 retries)` | automatyczne Xvfb przy braku `DISPLAY` | `autoXvfb: false` |
| `Couldn't find plugin "local" runner` | brak `@wdio/local-runner` (stan sprzed 02.10.2026) | środowisko jest już uzupełnione; sprawdź `ls …/node_modules/@wdio` |
| `Cannot find package '@wdio/globals'` | ESM nie czyta `NODE_PATH` | usuń import albo dowiąż `node_modules` (§4) |
| `Failed downloading chromedriver` | brak `wdio:chromedriverOptions.binary` | podaj lokalny sterownik |
| `session not created` | Chrome i chromedriver w innych wersjach głównych | porównaj `--version` obu |
| Chrome nie startuje | brak `--no-sandbox` | dodaj do `args` |
| `Expected … Received: "Przetwarzanie…"` | `getText()` bez czekania | `await expect(el).toHaveText()` (§5.2) |
| `element ("…") still not displayed after 5000ms` | zły selektor albo element w ramce / Shadow DOM | sprawdź w `browser.getPageSource()`, `switchFrame`, `>>>` |
| test przechodzi sam, a w zestawie nie | zależność od stanu innego testu | `beforeEach` przygotowuje stan; dane unikalne per test |
| procesy Chrome zostają po skrypcie | brak `deleteSession()` w gałęzi błędu | `try/finally` (§5.6) |
| `Unable to connect to "http://127.0.0.1:9999/"` | sterownik nie działa na podanym porcie | `curl …/status` przed testem |

## 8. Weryfikacja przed oddaniem

- [ ] `wdio run` kończy się kodem 0; raport spec z liczbą testów zgodną z planem.
- [ ] Każdy test uruchomiony pojedynczo (`--spec`) też przechodzi — brak zależności.
- [ ] Brak `browser.pause()` w testach (wyjątek: opisany i uzasadniony).
- [ ] Selektory z §6, bez ścieżek po strukturze DOM.
- [ ] Zrzuty porażek trafiają do `bledy/`; katalog w `.gitignore`.
- [ ] Po pracy: brak procesów `chromedriver` i Chrome z Twojego katalogu, serwer testowy zatrzymany.

## 9. Łączenie z innymi programami

- `tauri-driver`, `appium` — inne cele dla tych samych testów (§5.7).
- `regresja-wizualna-obrazow` (`odiff`, `dssim`) — porównanie zrzutów z `saveScreenshot()` z wzorcem.
- `lighthouse` — po teście funkcjonalnym audyt wydajności i dostępności tej samej strony.
- `newman` / `hurl` — przygotowanie danych testowych przez API przed testem UI (szybciej niż klikanie).
- `gotestsum`, `bats` — inne warstwy testów w tym samym CI; e2e zostaw na ścieżki krytyczne.

## 10. Licencja

WebdriverIO — MIT; chromedriver i Chrome for Testing — licencja BSD projektu Chromium.
