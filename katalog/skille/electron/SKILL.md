---
name: electron
description: "Electron 44 (Chromium 152, Node 24) na serwerze bez monitora: aplikacje desktopowe HTML/JS i ich automatyczne sprawdzanie — zrzuty i PDF okna (xvfb-run, czekanie na ready-to-show, inaczej UnknownVizError i zawieszenie), bezpieczna architektura (contextIsolation, sandbox, preload z contextBridge, walidacja IPC, CSP), testy procesu głównego. Sięgaj przy „zbuduj/sprawdź aplikację Electron”, „zrzut lub PDF z okna Electron”, „Electron czy Tauri”, „bezpieczny IPC w Electronie”."
---

# Electron — aplikacje desktopowe z Chromium i Node

## 1. Electron czy coś innego

| Potrzeba | Wybór | Dlaczego |
|---|---|---|
| Aplikacja desktop z identycznym renderowaniem wszędzie, bogaty ekosystem npm | **Electron** | własny Chromium w paczce (~100+ MB) |
| Mały instalator, niskie zużycie RAM, rdzeń w Rust | Tauri (skill `tauri`) | silnik WWW systemu, binarka kilka MB |
| Rdzeń w Go / C# / Rust bez HTML | skill `aplikacje-desktop-wails-dioxus-avalonia` | |
| Tylko zrzut lub PDF gotowej strony | `chrome-for-testing --headless`, `playwright` | bez pisania `main.js` |
| Testy E2E aplikacji Electron | `playwright` (`_electron.launch`) | klikanie, asercje w DOM |

Wersje (02.10.2026): `electron v44.4.5`, w aplikacji `process.versions`: chrome 152, node 24.
`electron-builder`/`electron-forge` nie ma w katalogu — instalator buduje się w projekcie
(`npm install --save-dev electron-builder`), po zgodzie na pobranie zależności.

## 2. Uruchamianie bez monitora (sprawdzone 02.10.2026)

```bash
timeout 30 xvfb-run -a electron main.js
```

- `xvfb-run -a` daje wirtualny ekran; bez niego okno się nie utworzy.
- **`--no-sandbox` nie jest potrzebne** — sprawdzone: te same skrypty działają z piaskownicą
  Chromium i bez niej (wcześniejsza teza skilla była błędna). Nie wyłączaj piaskownicy bez powodu.
- **Zawsze `timeout`** — proces główny bez `app.quit()`/`app.exit()` albo z nieobsłużonym błędem
  w obietnicy **nie kończy się** (sprawdzone: `UnhandledPromiseRejectionWarning: Error:
  UnknownVizError` i wisi do limitu).

## 3. Przepis: zrzut i PDF z okna — niezawodnie

```js
// raport.js
const { app, BrowserWindow } = require('electron');
const fs = require('fs');
app.whenReady().then(async () => {
  try {
    const w = new BrowserWindow({ width: 800, height: 600, show: false, useContentSize: true });
    const gotowe = new Promise(r => w.once('ready-to-show', r));
    await w.loadURL('data:text/html;charset=utf-8,' + encodeURIComponent(
      '<h1 style="color:red">Faktura 12/2026</h1><p>Kwota: 123,00 zł — ąćęłńóśźż</p>'));
    await gotowe;                                         // pierwsza klatka narysowana
    fs.writeFileSync('zrzut.png', (await w.webContents.capturePage()).toPNG());
    fs.writeFileSync('strona.pdf', await w.webContents.printToPDF({ printBackground: true, pageSize: 'A4' }));
    app.exit(0);
  } catch (e) { console.error('BLAD', e.message); app.exit(1); }
});
```

Wyniki: 3 przebiegi po 0,29–0,33 s; `zrzut.png` 800 × 600; PDF 13 880 B, `pdftotext` odczytuje
polskie znaki. Decyzje:

- **`capturePage` od razu po `loadURL` zawodzi** (`UnknownVizError`) — okno ukryte nie ma jeszcze
  klatki. Czekaj na `ready-to-show` (pewne) albo 200–300 ms (działa, ale to zgadywanie).
- `useContentSize: true` — wymiary dotyczą treści; bez niego zrzut miał 800 × 572 (ramka okna).
- `printBackground: true` — domyślnie tła CSS nie trafiają do PDF.
- Strona z sieci: najpierw `did-finish-load`, potem fonty (`document.fonts.ready` przez
  `executeJavaScript`) — inaczej PDF z zastępczym krojem.
- `try/catch` + `app.exit(kod)` — kod wyjścia mówi skryptowi, czy się udało.

## 4. Bezpieczna architektura aplikacji

### Lista kontrolna (każde okno)

| Ustawienie / praktyka | Wartość | Po co |
|---|---|---|
| `contextIsolation` | `true` (domyślne) | strona nie dotyka obiektów preload |
| `nodeIntegration` | `false` (domyślne) | strona bez `require`, `process` |
| `sandbox` | `true` | renderer bez dostępu do systemu; preload tylko z API `electron` |
| preload | `contextBridge.exposeInMainWorld` z **wąskimi** funkcjami | nie wystawiaj `ipcRenderer` ani `fs` w całości |
| `ipcMain.handle` | sprawdza argumenty i nadawcę (`event.senderFrame.url`) | strona może zostać przejęta (XSS) |
| treść zdalna | nigdy w oknie z preloadem dającym uprawnienia | XSS = dostęp do API mostu |
| CSP | `<meta http-equiv="Content-Security-Policy" content="default-src 'self'">` | blokuje skrypty z zewnątrz |
| nawigacja | `will-navigate`/`setWindowOpenHandler` — odrzucaj obce adresy | brak przejęcia okna |
| `webSecurity` | nie wyłączaj | |

### Most IPC (sprawdzony 02.10.2026 w trybie `sandbox: true`)

```js
// preload.js
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('danaco', { wersjaAplikacji: () => ipcRenderer.invoke('wersja-aplikacji') });
// main.js
ipcMain.handle('wersja-aplikacji', () => app.getVersion());
new BrowserWindow({ show: false, webPreferences: { preload: __dirname + '/preload.js', contextIsolation: true, nodeIntegration: false, sandbox: true } });
```

Wynik: strona wyświetliła „wersja: 44.4.5” przez most, a `typeof require` w stronie to
`undefined` — renderer nie ma Node. Pełne pliki próbne: `proby/main-ipc.js`, `proby/preload.js`,
`proby/index-ipc.html`.

## 5. Sprawdzanie aplikacji

- **Stan DOM bez obrazka:** `await w.webContents.executeJavaScript('document.querySelector("#w").textContent')`
  — asercja na tekście jest pewniejsza niż porównanie zrzutów.
- **Zrzuty do regresji wizualnej:** stały rozmiar (`useContentSize`), stałe fonty, porównanie
  narzędziem obrazów z progiem (nie bajt w bajt — antyaliasing się różni).
- **E2E:** `playwright` ma `_electron.launch({ args: ['main.js'] })` — klikanie i asercje jak w
  przeglądarce (skill `playwright`).
- **Wersje silników** przy problemie zgodności: `console.log(JSON.stringify(process.versions))`.
- **Pamięć i start:** Electron to Chromium + Node — kilkaset MB RAM na okno; mierz `process.getProcessMemoryInfo()`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi do `timeout` | nieobsłużone odrzucenie obietnicy, brak `app.exit` | `try/catch`, `app.exit(kod)` |
| `UnknownVizError` przy `capturePage` | brak klatki w ukrytym oknie | `ready-to-show` przed zrzutem |
| zrzut niższy niż `height` | rozmiar okna z ramką | `useContentSize: true` |
| PDF bez tła | domyślnie bez | `printBackground: true` |
| `Missing X server or $DISPLAY` | brak ekranu | `xvfb-run -a` |
| `require is not defined` w stronie | tak ma być (`nodeIntegration: false`) | funkcja przez `contextBridge` |
| `preload-error: module not found: fs` przy `sandbox: true` (sprawdzone) | preload w piaskownicy ma tylko `electron` i część API | logikę z `fs` przenieś do procesu głównego (IPC) |

## 7. Łączenie z innymi programami

- `playwright` — testy E2E aplikacji Electron.
- `chrome-for-testing` — zrzuty/PDF stron bez aplikacji.
- `tauri`, `aplikacje-desktop-wails-dioxus-avalonia` — alternatywy.
- `drawio` — przykład gotowej aplikacji Electron na serwerze (eksport przez `xvfb-run`).
- `appimage-budowanie` — zasady zgodności glibc przy dystrybucji na Linuksa.
- `eslint` z `eslint-plugin-security`, `npm audit` — kontrola zależności aplikacji.

Licencja: Electron — MIT; Chromium — BSD i inne (lista w `LICENSES.chromium.html` paczki).
