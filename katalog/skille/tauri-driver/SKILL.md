---
name: tauri-driver
description: "tauri-driver 2.1.0 — pośrednik WebDriver dla aplikacji Tauri na Linuksie (mostkuje polecenia Selenium/WebdriverIO do natywnego WebKitWebDriver silnika WebKitGTK). Sięgaj po ten skill, gdy trzeba napisać albo uruchomić test E2E okna aplikacji desktopowej Tauri Danaco (klikanie w natywnym oknie, sprawdzanie tekstu na stronie renderowanej przez rdzeń Rust + frontend web) przez WebdriverIO/Selenium, gdy pada „test E2E Tauri”, „WebdriverIO dla aplikacji desktopowej”, „sterownik WebDriver do okna WebKitGTK”, „czy okno Danaco Console klika się poprawnie”. To NARZĘDZIE POMOCNICZE — budowa i konfiguracja samej aplikacji Tauri (ikony, `tauri.conf.json`, `tauri build`) należy do skilla `tauri`; ten skill dotyczy testowania zbudowanej aplikacji przez WebDriver."
---

# tauri-driver — testy E2E okna aplikacji Tauri (WebDriver)

## 1. Czym jest i kiedy po niego sięgać

`tauri-driver` 2.1.0 to bezstanowy pośrednik: przyjmuje żądania WebDriver (Selenium, WebdriverIO,
`curl`) i przekazuje je do `WebKitWebDriver` (WebKitGTK 2.52.6, `/usr/bin/WebKitWebDriver`), który
uruchamia **binarkę aplikacji Tauri** i steruje jej oknem jak kartą przeglądarki.

```
klient (wdio / curl) ──--port──▶ tauri-driver ──--native-port──▶ WebKitWebDriver ──▶ okno aplikacji (wry/WebKitGTK)
```

**Sprawdzone 02.10.2026 end-to-end** na zbudowanej aplikacji próbnej Tauri 2 (przepis 1): sesja,
selektory CSS, kliknięcia, wpisywanie, wywołanie komendy Rusta przez `invoke`, zrzut ekranu,
WebdriverIO z mocha — wszystko działa pod `xvfb-run`.

**Kiedy NIE używać:**
- Logika frontendu bez rdzenia (komponenty, formularze) → `vitest` + Testing Library albo
  `playwright` na serwerze deweloperskim frontendu — szybciej, stabilniej, wiele przeglądarek.
- Logika Rusta (komendy, stan) → testy `cargo test` / `cargo nextest` wywołujące funkcje wprost.
- Strona WWW w Firefoksie → `geckodriver`; w Chromium/WebKit → `playwright`.
- Windows/macOS/Android/iOS — inne sterowniki (`msedgedriver`, brak WebDriver na macOS, `maestro`).

`tauri-driver` jest dla tego, czego nie da się sprawdzić gdzie indziej: **czy okno startuje, czy
granica frontend ↔ Rust (`invoke`, zdarzenia, uprawnienia `capabilities`) działa w zbudowanej
aplikacji, czy WebKitGTK renderuje to, co Chromium w testach frontendu.**

## 2. Wiedza dziedzinowa: dobry test E2E aplikacji desktopowej

1. **Mało i o granicach.** E2E jest wolny i kruchy — kilka scenariuszy „ścieżki krytycznej”
   (start, logowanie, główna akcja z wywołaniem Rusta, zapis/odczyt), a nie pokrycie każdego
   przycisku. Szczegóły testuj niżej w piramidzie.
2. **Stabilne selektory.** `id` albo `data-testid`, nie klasy CSS ani tekst, który zmienia
   tłumaczenie. Tekst sprawdzaj w asercji, nie w selektorze.
3. **Czekanie na stan, nie `sleep`.** Asercje `expect(...).toHaveText()` WebdriverIO czekają same
   (domyślnie 3 s); w surowym protokole odpytuj w pętli. Wywołanie `invoke` jest asynchroniczne —
   wynik pojawia się po chwili.
4. **Izolacja danych.** Aplikacja zapisuje localStorage, IndexedDB i pamięć podręczną WebKit w
   `$XDG_DATA_HOME/<identifier>` (sprawdzone: `…/pl.danaco.probna/localstorage`, `WebKitCache`,
   `hsts-storage.sqlite`). Stan przenosi się między przebiegami → test „przechodzi tylko za drugim
   razem”. Każdy przebieg: świeży `XDG_DATA_HOME` ustawiony przy starcie mostu (przepis 4).
5. **Dowód przy awarii.** Zrzut ekranu i log mostu przy każdym niepowodzeniu (przepis 3, `afterTest`).
6. **Ten sam build co wydanie.** Testuj binarkę `release` przed wydaniem; `debug` do pisania testów
   (inna szybkość, inne `devtools`).
7. **Środowisko jak u użytkownika?** WebKitGTK ≠ Chromium: CSS (`:has`, `backdrop-filter`), API
   (WebGPU, niektóre kodeki) różnią się — właśnie to E2E w oknie Tauri wyłapuje.

## 3. Ścieżki i środowisko

| Element | Ścieżka |
|---|---|
| `tauri-driver` | `/danaco-nexus/danaco-programs/bin/tauri-driver` → `/danaco-nexus/danaco-programs/kod/cargo-narzedzia-p2a/program/bin/tauri-driver`; brak `--version` (wersja z rejestru) |
| sterownik natywny | `/usr/bin/WebKitWebDriver` (pakiet `webkitgtk-webdriver` 2.52.6); port podaje się ze znakiem `=` (`--port=4457`), ze spacją wypisuje tylko `Usage` |
| WebdriverIO | `wdio` → `/danaco-nexus/danaco-programs/web/webdriverio/srodowisko` (moduły `@wdio/local-runner`, `mocha-framework`, `spec-reporter`, `xvfb`) |
| budowa aplikacji | `cargo` 1.98.1, `tauri` CLI 2.11, biblioteki `webkit2gtk-4.1`, `libsoup-3.0`, `gtk+-3.0` obecne |
| ekran wirtualny | `xvfb-run -a` |

Opcje mostu (pełne `--help`): `--port`, `--native-port`, `--native-host` (Linux), `--native-driver
PATH`. Nieznana flaga → `Error: unused arguments left: [...]`. Na współdzielonym serwerze zawsze
własna para portów (sprawdź `ss -ltn`).

## 4. Przepisy

### Przepis 1 — minimalna aplikacja Tauri 2 do testów (gdy nie ma żadnej)
Sprawdzone 02.10.2026: pierwsza kompilacja `cargo build -j 8` **≈ 2 min**, `target/` **1,1 GB**,
pobrane crates 201 MB, binarka debug 24,6 MB; przebudowa po zmianie `main.rs` — 12 s.
```
app/Cargo.toml          [build-dependencies] tauri-build = "2"; [dependencies] tauri = "2", serde_json = "1"
app/build.rs            fn main() { tauri_build::build() }
app/src/main.rs         #[tauri::command] fn przywitaj(imie: &str) -> String { … }
                        tauri::Builder::default().invoke_handler(tauri::generate_handler![przywitaj])
                          .run(tauri::generate_context!()).expect("…");
app/tauri.conf.json     {"productName":"probna","version":"0.1.0","identifier":"pl.danaco.probna",
                         "build":{"frontendDist":"dist"},
                         "app":{"withGlobalTauri":true,"windows":[{"title":"Próbna","width":800,"height":600}],
                                "security":{"csp":null}}}
app/capabilities/default.json  {"identifier":"default","windows":["main"],"permissions":["core:default"]}
app/icons/icon.png      512×512 RGBA
app/dist/index.html     przyciski z id, wywołanie window.__TAURI__.core.invoke('przywitaj', {imie})
```
```bash
export CARGO_HOME=$TMPDIR/tauri/cargo CARGO_TARGET_DIR=$TMPDIR/tauri/target   # nie zaśmiecaj wspólnego cargo
nice -n 19 ionice -c3 timeout 1800 cargo build -j 8
```
Pułapka: ikona bez kanału alfa → błąd makra `generate_context!`: `icon …/icons/icon.png is not RGBA`.
Naprawa: `magick … -alpha set -define png:color-type=6 icons/icon.png`. `target/` usuń po pracy.
Pełny projekt z `tauri init`/`tauri icon` — skill `tauri`.

### Przepis 2 — sesja przez surowy protokół (najszybsza diagnoza)
```bash
nohup xvfb-run -a tauri-driver --port 4455 --native-port 4456 > driver.log 2>&1 &
until curl -sf http://127.0.0.1:4455/status >/dev/null; do sleep 0.5; done
B=http://127.0.0.1:4455; APP=$PWD/target/debug/probna
SID=$(curl -s -X POST $B/session -H 'Content-Type: application/json' \
  -d "{\"capabilities\":{\"alwaysMatch\":{\"tauri:options\":{\"application\":\"$APP\"}}}}" | jq -r .value.sessionId)
el(){ curl -s -X POST $B/session/$SID/element -H 'Content-Type: application/json' \
  -d "{\"using\":\"css selector\",\"value\":\"$1\"}" | jq -r '.value|to_entries[0].value'; }
L=$(el '#licznik'); curl -s -X POST $B/session/$SID/element/$L/click -H 'Content-Type: application/json' -d '{}'
curl -s $B/session/$SID/element/$L/text | jq -r .value
curl -s $B/session/$SID/screenshot | jq -r .value | base64 -d > zrzut.png
curl -s -X DELETE $B/session/$SID
```
Sprawdzone: sesja otwarta w **0,73 s** (`browserName: "wry"`, `browserVersion: "0.57"`), tytuł okna
„Próbna”, 3 kliknięcia → „Kliknięto 3 razy”, wpisanie „Ania” + klik → tekst z Rusta „Witaj, Ania!
Pozdrowienia z Rusta.”, zrzut PNG 800×600 (rozmiar okna z `tauri.conf.json`). `DELETE` zamyka proces
aplikacji. Strona ma adres `tauri://localhost`. Element zwracany jest pod kluczem
`element-6066-11e4-a52e-4f735466cecf` — stąd `to_entries[0].value`.

### Przepis 3 — WebdriverIO (mocha) ze zrzutem przy awarii
`wdio.conf.mjs` w katalogu testów projektu:
```js
export const config = {
  runner: 'local', hostname: '127.0.0.1', port: 4455,          // = --port mostu
  specs: ['./test/**/*.e2e.mjs'], maxInstances: 1,
  capabilities: [{ 'tauri:options': { application: '/proj/src-tauri/target/release/aplikacja' } }],
  logLevel: 'warn', outputDir: './logi', framework: 'mocha', reporters: ['spec'],
  mochaOpts: { ui: 'bdd', timeout: 60000 },
  afterTest: async (test, ctx, { passed }) => {
    if (!passed) await browser.saveScreenshot(`./logi/awaria-${Date.now()}.png`);
  },
};
```
```js
// test/aplikacja.e2e.mjs
describe('Aplikacja', () => {
  it('wywołuje komendę Rusta', async () => {
    await $('#imie').setValue('Ola');
    await $('#przywitaj').click();
    await expect($('#wynik')).toHaveText('Witaj, Ola! Pozdrowienia z Rusta.');
  });
});
```
```bash
. /etc/profile.d/51-danaco-cache.sh; timeout 300 wdio run wdio.conf.mjs
```
Sprawdzone: 4 testy w 4 s (3 zaliczone, 1 celowo błędny: raport `Expected: "coś innego" Received:
"Witaj, Ola! …"`, zrzut zapisany w `logi/`), kod wyjścia 1 przy niepowodzeniu.
**Pułapka:** `browserName: 'wry'` w capabilities → `Failed to match capabilities`. Nie podawaj
`browserName`. `maxInstances: 1` — most obsługuje jedną sesję (przepis 5).

### Przepis 4 — izolowany przebieg (dane aplikacji, porty, sprzątanie)
```bash
RUN=$TMPDIR/e2e-$(date +%s); mkdir -p $RUN/dane
XDG_DATA_HOME=$RUN/dane XDG_CACHE_HOME=$RUN/dane/cache \
  nohup xvfb-run -a tauri-driver --port 4455 --native-port 4456 > $RUN/driver.log 2>&1 &
trap 'kill $(ss -ltnp | grep ":4455 " | grep -o "pid=[0-9]*" | cut -d= -f2) 2>/dev/null' EXIT
```
Środowisko mostu dziedziczy `WebKitWebDriver` i aplikacja — sprawdzone: localStorage i `WebKitCache`
powstały w `$RUN/dane/pl.danaco.probna/`, nie we wspólnym `XDG_DATA_HOME` konta. Zabicie mostu
(PID z `ss`) kończy też `xvfb-run` i Xvfb — po teście nie zostaje żaden proces (sprawdzone).

### Przepis 5 — diagnostyka warstwami
1. `curl -s http://127.0.0.1:4455/status` → `{"ready":true,"message":"No sessions"}` — most żyje;
   `{"ready":false,"message":"A session already exists"}` — wisi poprzednia sesja (zamknij ją `DELETE`
   albo zrestartuj most).
2. `WebKitWebDriver --port=4457 &` + `/status` — warstwa natywna osobno.
3. Sesja z `curl` (przepis 2) — jeśli działa, a wdio nie, problem leży w konfiguracji klienta.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `session not created: Maximum number of active sessions` | druga sesja na tym samym moście | jedna sesja na most; równolegle — osobne pary portów i osobne `XDG_DATA_HOME` |
| `Failed to connect to browser: Failed to execute child process “/ścieżka” (No such file or directory)` | zła ścieżka `application` | `test -x` binarki, ścieżka bezwzględna |
| sesja bez `tauri:options` otwiera się, ale `browserName: "MiniBrowser"` | brak capability → WebKitWebDriver startuje swoją przeglądarkę testową | zawsze `tauri:options.application`; sprawdzaj `browserName == "wry"` |
| `curl` dostaje pustą odpowiedź, w logu `Failed to initialize GTK` | most bez ekranu X | `xvfb-run -a tauri-driver …` |
| `Failed to match capabilities` w wdio | `browserName` w capabilities | usuń `browserName` |
| `address already in use` | poprzedni most żyje | `ss -ltnp \| grep :PORT` → `kill PID` (nie `pkill`) |
| test przechodzi raz tak, raz nie | dane z poprzedniego przebiegu, wyścig z `invoke` | przepis 4; asercje czekające zamiast `sleep` |
| `invoke` nic nie zwraca | komenda niezarejestrowana w `generate_handler!`, brak `withGlobalTauri`, brak uprawnienia w `capabilities` | konsola: `execute/sync` z `return typeof window.__TAURI__`; skill `tauri` |

### Przepis 6 — wykonanie JS w oknie (stan, diagnostyka)
```bash
curl -s -X POST $B/session/$SID/execute/sync -H 'Content-Type: application/json' \
  -d '{"script":"return [location.href, typeof window.__TAURI__, navigator.userAgent];","args":[]}'
```
Sprawdzone: `["tauri://localhost", "object", "… AppleWebKit/605.1.15 … Safari/605.1.15"]`. Przydatne do
sprawdzenia, czy API Tauri jest wstrzyknięte i jaki silnik renderuje stronę.

## 5. Proces jakości

`bramka` (lint, typy, testy jednostkowe dotknięte zmianą) w pętli podczas kodowania → testy
komponentów frontendu (`vitest`) i Rusta (`cargo nextest`) → **E2E przez `tauri-driver` przed
scaleniem/wydaniem**, na buildzie `release`, w izolowanym przebiegu (przepis 4), z raportem `spec`
i zrzutami awarii. Koszt: pierwsza kompilacja minuty i ~1 GB `target/`; sam przebieg testów sekundy.

## 6. Łączenie z innymi programami katalogu

- `tauri` — budowa aplikacji, `tauri.conf.json`, `capabilities`, ikony (`tauri icon`).
- `wdio` — klient testów; `playwright` — testy frontendu poza oknem Tauri.
- `geckodriver` — WebDriver dla Firefoksa (inna rola).
- `magick compare` — porównanie zrzutów ekranu z wzorcem (regresja wizualna okna).
- Skille pluginu `most-tauri`, `kanal-websocket` — gdzie szukać przyczyny, gdy okno nie dostaje
  danych z rdzenia Danaco Console.

## Licencja

`tauri-driver` — MIT lub Apache-2.0; WebKitGTK/`WebKitWebDriver` — LGPL-2.1.
