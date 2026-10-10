---
name: electron
description: "Electron 44.4 (Chromium 152, Node 24.21) uruchamia aplikacje desktopowe z HTML, CSS i JS z własnym Chromium — na serwerze bez monitora pod xvfb-run: zrzut PNG i PDF okna (czekanie na ready-to-show, inaczej UnknownVizError), bezpieczny most IPC (contextIsolation, sandbox, preload z contextBridge, kontrola nadawcy, CSP), Node bez okna przez ELECTRON_RUN_AS_NODE. Używaj zawsze, gdy pada „aplikacja Electron”, „uruchom lub sprawdź okno Electron”, „zrzut albo PDF z okna”, „bezpieczny IPC w Electronie”, „wersja Chromium w Electronie”, „Electron czy Tauri”. Mały instalator na WebView systemu to tauri, Go z HTML wails, sam zrzut strony playwright."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (okno tylko pod xvfb-run); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0698
  program: electron
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "44.4.5"
---

# electron

Electron to Chromium i Node w jednym procesie: proces główny (Node, okna, system plików) i procesy
renderujące (strony). Ten plik mówi, jak uruchamiać i sprawdzać aplikację na serwerze bez ekranu
i jak zbudować most między stroną a procesem głównym, żeby przejęta strona nie dostała systemu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `electron` → plik wykonywalny w `kod/electron/program/44.4.5/` |
| wersje | Electron 44.4.5, Chromium 152.0.7977.130, Node 24.21.0 |
| ekran | brak — każde uruchomienie z oknem pod `xvfb-run -a` |
| piaskownica Chromium | działa; `--no-sandbox` nie jest potrzebne — nie wyłączaj jej |
| pakowanie | `electron-builder` i `electron-forge` nie ma w katalogu — instalują się w projekcie przez `npm` |

Kiedy co innego: mały instalator i WebView systemu, rdzeń w Rust — `tauri`; Go z HTML — `wails`;
C# z XAML — `avalonia-nowy`; zrzut lub PDF zwykłej strony bez aplikacji — `playwright` albo
`chrome-for-testing --headless`; testy E2E aplikacji Electron — `playwright` (`_electron.launch`).

## Przepisy

### Wersje silników

```bash przepis
electron --version
ELECTRON_RUN_AS_NODE=1 electron -e "console.log('chrome', process.versions.chrome, 'node', process.versions.node)"
# oczekiwane: v44.4.5
# oczekiwane: chrome 152.0.7977.130 node 24.21.0
```

`ELECTRON_RUN_AS_NODE=1` zamienia Electron w zwykły Node tej samej wersji — do skryptów
i sprawdzania zgodności modułów natywnych bez okna.

### Zrzut PNG i PDF z okna

```bash przepis
printf '<!doctype html><meta charset="utf-8"><h1 style="color:red">Faktura 12/2026</h1><p>Kwota: 123,00 zł — ąćęłńóśźż</p>\n' > f.html
timeout 60 xvfb-run -a electron "$SKILL_DIR/scripts/raport-okna.js" f.html zrzut.png raport.pdf 2>/dev/null
file zrzut.png | grep -o '800 x 600'
pdftotext raport.pdf - | grep -o 'ąćęłńóśźż'
# oczekiwane: zapisano zrzut.png (800x600) i raport.pdf
# oczekiwane: 800 x 600
# oczekiwane: ąćęłńóśźż
```

Skrypt czeka na `ready-to-show` i `document.fonts.ready`: zrzut wykonany od razu po `loadURL`
kończy się `UnknownVizError`, a PDF przed załadowaniem fontów ma krój zastępczy.
`useContentSize: true` daje wymiar treści (bez niego 800 × 572 — odjęta ramka),
`printBackground: true` zachowuje tła CSS.

### Bezpieczny most IPC

```bash przepis
cp -r "$SKILL_DIR/assets/most-ipc" .
timeout 60 xvfb-run -a electron most-ipc/main.js 2>/dev/null
# oczekiwane: DOM: wersja: 44.4.5; require w stronie: undefined
```

Strona wywołuje `window.danaco.wersjaAplikacji()`, preload przekazuje to przez
`ipcRenderer.invoke`, proces główny sprawdza nadawcę i odpowiada. W stronie nie ma `require` —
renderer nie ma Node. Okno blokuje nawigację i nowe okna, strona ma CSP.

### Proces bez zakończenia

```bash przepis
printf 'const { app } = require("electron");\napp.whenReady().then(() => { Promise.reject(new Error("brak obsługi")); });\n' > wisi.js
timeout 8 xvfb-run -a electron wisi.js > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: kod=124
```

Proces główny bez `app.exit()` albo z nieobsłużonym odrzuceniem obietnicy nie kończy się nigdy.
Każde uruchomienie w skrypcie: `timeout`, `try/catch` i `app.exit(kod)`.

## Lista kontrolna bezpieczeństwa okna

| Ustawienie | Wartość | Po co |
|---|---|---|
| `contextIsolation` | `true` (domyślne) | strona nie dotyka obiektów preloadu |
| `nodeIntegration` | `false` (domyślne) | strona bez `require` i `process` |
| `sandbox` | `true` | renderer bez dostępu do systemu; preload ma tylko API `electron` |
| preload | `contextBridge.exposeInMainWorld` z wąskimi funkcjami | nie wystawiaj całego `ipcRenderer` ani `fs` |
| `ipcMain.handle` | sprawdza argumenty i `event.senderFrame.url` | przejęta strona (XSS) nie wywoła wszystkiego |
| treść zdalna | nigdy w oknie z preloadem dającym uprawnienia | XSS dałby dostęp do mostu |
| CSP | `default-src 'self'` | blokuje skrypty z zewnątrz |
| nawigacja | `will-navigate` i `setWindowOpenHandler` odrzucają obce adresy | brak przejęcia okna |
| `webSecurity` | nie wyłączaj | |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Missing X server or $DISPLAY` | brak ekranu | `xvfb-run -a` |
| proces wisi do `timeout` | brak `app.exit`, nieobsłużone odrzucenie | `try/catch`, `app.exit(kod)` |
| `UnknownVizError` przy `capturePage` | ukryte okno nie ma jeszcze klatki | czekaj na `ready-to-show` |
| zrzut niższy niż `height` | wymiar okna z ramką | `useContentSize: true` |
| PDF bez tła | domyślnie bez | `printBackground: true` |
| `ERR_FAILED … loading 'file:///…/electron'` we własnym skrypcie | `process.argv` zaczyna się od ścieżki Electron i skryptu | argumenty bierz za pozycją skryptu w `process.argv` |
| `require is not defined` w stronie | tak ma być | funkcja przez `contextBridge` |
| `module not found: fs` w preloadzie | preload w piaskownicy ma tylko `electron` | logikę z `fs` przenieś do procesu głównego |
| ostrzeżenia `dbus`, `libEGL`, `GPU` pod Xvfb | brak magistrali i GPU | nieszkodliwe; filtruj stderr |

Sprawdzanie aplikacji: stan DOM przez `webContents.executeJavaScript` (pewniejszy niż porównanie
zrzutów); zrzuty do regresji przy stałym rozmiarze i fontach, porównanie z progiem; pamięć
okna — `process.getProcessMemoryInfo()` (kilkaset MB na okno to norma).

## Pliki paczki

- `scripts/raport-okna.js` — zrzut PNG i PDF A4 z pliku HTML albo adresu; użyj przy każdym
  „pokaż, jak wygląda okno” albo „zrób PDF z widoku”.
- `assets/most-ipc/main.js`, `assets/most-ipc/preload.js`, `assets/most-ipc/index.html` — wzór
  bezpiecznego okna z mostem IPC i CSP; kopiuj jako punkt startu nowej aplikacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `electron` · danaco-id-0698 · plik `SKILL.md`
