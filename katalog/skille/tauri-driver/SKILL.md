---
name: tauri-driver
description: "Pośrednik WebDriver dla aplikacji Tauri na Linuksie (tauri-driver 2.1.0): przyjmuje żądania WebdriverIO, Selenium albo curl i przekazuje je do WebKitWebDriver (WebKitGTK 2.52), który uruchamia zbudowaną binarkę Tauri i steruje jej oknem pod xvfb-run — klikanie, wpisywanie, wywołania komend Rusta przez invoke, zrzuty ekranu, JavaScript w oknie. Używaj zawsze, gdy trzeba przetestować end-to-end okno aplikacji desktopowej Tauri (np. Danaco Console), gdy pada „test E2E Tauri”, „WebdriverIO dla aplikacji desktopowej”, „czy okno startuje i invoke działa”, „sterownik WebDriver dla WebKitGTK”, także gdy użytkownik nie wymienia tauri-driver. Budowa aplikacji to tauri i cargo, testy frontendu bez okna playwright albo vitest, logika Rusta cargo nextest."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1056
  program: tauri-driver
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "2.1.0"
---

# tauri-driver

tauri-driver jest bezstanowym mostem: klient WebDriver (wdio, Selenium, curl) mówi do niego jak
do zwykłego sterownika, a on przekazuje polecenia do `WebKitWebDriver`, który startuje binarkę
aplikacji Tauri i steruje jej oknem jak kartą przeglądarki.

```
klient (wdio, curl) --port--> tauri-driver --native-port--> WebKitWebDriver --> okno aplikacji (wry, WebKitGTK)
```

E2E w oknie sprawdza to, czego nie widać gdzie indziej: czy okno startuje, czy granica frontend ↔
Rust (`invoke`, zdarzenia, uprawnienia `capabilities`) działa w zbudowanej aplikacji i czy
WebKitGTK renderuje to, co Chromium w testach frontendu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tauri-driver` → `/danaco-nexus/danaco-programs/bin/tauri-driver` → `kod/cargo-narzedzia-p2a/program/bin/tauri-driver`; brak `--version` (wersja 2.1.0 z instalacji) |
| opcje | `--port`, `--native-port`, `--native-host`, `--native-driver PATH`; nieznana flaga: `Error: unused arguments left` |
| sterownik natywny | `/usr/bin/WebKitWebDriver` (pakiet `webkitgtk-webdriver` 2.52.6); port tylko ze znakiem `=` (`--port=4457`), ze spacją wypisuje `Usage` |
| ekran | okno wymaga X — `xvfb-run -a tauri-driver …` |
| klient | `wdio` 9.32 (`@wdio/local-runner`, `mocha-framework`, `spec-reporter` w środowisku globalnym) albo `curl` + `jq` |
| budowa aplikacji | `cargo` 1.98, Tauri 2; pierwsza budowa aplikacji próbnej ok. 2–2,5 min przy `-j 4`, `target/` ok. 1,2 GB |

Na współdzielonym serwerze zawsze własna para portów i własne `XDG_DATA_HOME` dla przebiegu.
Paczka ma bibliotekę powłoki `scripts/webdriver.sh`: `wd_start KATALOG` uruchamia most pod
`xvfb-run` w osobnej grupie procesów, z losowym portem i danymi aplikacji w `KATALOG/dane`;
`wd_sesja`, `wd_el`, `wd_klik`, `wd_wpisz`, `wd_tekst`, `wd_czekaj_tekst`, `wd_js`, `wd_zrzut`
mówią surowym protokołem; `wd_stop` zamyka sesję i całą grupę (Xvfb, WebKitWebDriver,
aplikacja) — po teście nie zostaje żaden proces.

Kiedy co innego: logika frontendu bez rdzenia — `vitest` albo `playwright` na serwerze
deweloperskim frontendu; logika Rusta — `cargo nextest`; strona WWW w Firefoksie — `geckodriver`;
budowa, ikony, `tauri.conf.json` — `tauri`; Android i iOS — `appium`, `maestro`.

## Przepisy

### Most, warstwy i błędy sesji (bez aplikacji)

```bash przepis
. $SKILL_DIR/scripts/webdriver.sh
wd_start $PWD/przebieg; trap wd_stop EXIT
curl -s $WD/status; echo
wd_sesja /nie/ma/aplikacji || echo "kod=$?"
curl -s -X POST $WD/session -H 'Content-Type: application/json' -d '{"capabilities":{}}' | jq -r .value.capabilities.browserName
# oczekiwane: "ready":true,"message":"No sessions"
# oczekiwane: Failed to execute child process “/nie/ma/aplikacji”
# oczekiwane: kod=1
# oczekiwane: MiniBrowser
```

Diagnozę prowadź warstwami: `/status` mostu, potem sam `WebKitWebDriver --port=N` i jego
`/status`, potem sesja z `curl`; jeśli `curl` działa, a wdio nie, błąd leży w konfiguracji
klienta. Sesja bez `tauri:options.application` nie jest błędem — WebKitWebDriver otwiera wtedy
swoją przeglądarkę testową `MiniBrowser`, a test sprawdza nie tę aplikację. Prawidłowa sesja
zgłasza `browserName: "wry"`.

### Składnia portu sterownika natywnego

```bash przepis
P=$((20000 + RANDOM % 20000))
{ timeout 3 WebKitWebDriver --port $P || true; } | head -n 1
timeout 3 WebKitWebDriver --port=$P >/dev/null 2>&1 & sleep 1
curl -s 127.0.0.1:$P/status; echo; wait
# oczekiwane: Usage: WebKitWebDriver options
# oczekiwane: "ready":true
```

Most podaje port sterownikowi sam (`--native-port`); ręczne `WebKitWebDriver` przydaje się tylko
w diagnozie warstw.

### Pełny test okna: budowa, surowy protokół, WebdriverIO

```bash przepis
# limit: 900
APP=$($SKILL_DIR/scripts/zbuduj-aplikacje-probna.sh $PWD/budowa)
. $SKILL_DIR/scripts/webdriver.sh; wd_start $PWD/przebieg; trap wd_stop EXIT; wd_sesja "$APP"
L=$(wd_el '#licznik'); wd_klik $L; wd_klik $L; wd_tekst $L
wd_wpisz $(wd_el '#imie') Ania; wd_klik $(wd_el '#przywitaj')
wd_czekaj_tekst $(wd_el '#wynik') 'Witaj, Ania! Pozdrowienia z Rusta.'
wd_js 'return [location.href, typeof window.__TAURI__];'; wd_zrzut okno.png; file okno.png
curl -s -X DELETE $WD/session/$SID >/dev/null; SID=
mkdir wdio && cp -a $SKILL_DIR/assets/wdio/. wdio/ && cd wdio
WD_PORT=$WD_PORT APLIKACJA=$APP env -u DISPLAY wdio run wdio.conf.mjs 2>&1 | grep -E 'passing|failing'
# oczekiwane: Kliknięto 2 razy
# oczekiwane: Witaj, Ania! Pozdrowienia z Rusta.
# oczekiwane: ["tauri://localhost","object"]
# oczekiwane: PNG image data, 800 x 600
# oczekiwane: 2 passing
```

`scripts/zbuduj-aplikacje-probna.sh` buduje z `assets/aplikacja-probna` minimalną aplikację
Tauri 2 (licznik kliknięć, pole, komenda Rusta `przywitaj` przez `invoke`); własną aplikację
testuj tak samo, podając jej binarkę. Wynik `invoke` przychodzi asynchronicznie — czekaj na tekst
(`wd_czekaj_tekst`, w wdio `await expect(el).toHaveText(…)`), nie odczytuj go od razu.
`DELETE` sesji zamyka proces aplikacji; most obsługuje jedną sesję naraz. Element wraca pod
kluczem `element-6066-11e4-a52e-4f735466cecf` — stąd `to_entries[0].value` w `wd_el`.

## Dobry test E2E aplikacji desktopowej

1. Mało i o granicach: start, główna akcja z wywołaniem Rusta, zapis i odczyt. Szczegóły niżej
   w piramidzie (vitest, cargo nextest).
2. Stabilne selektory: `id` albo `data-testid`; tekst sprawdzaj w asercji, nie w selektorze.
3. Czekanie na stan, nie `sleep`.
4. Izolacja danych: aplikacja zapisuje localStorage, IndexedDB i pamięć WebKit
   w `$XDG_DATA_HOME/<identifier>`; bez świeżego katalogu test „przechodzi dopiero za drugim
   razem”. `wd_start` ustawia go dla mostu, a WebKitWebDriver i aplikacja go dziedziczą.
5. Dowód przy awarii: zrzut z haka `afterTest` (wzorzec w `assets/wdio/wdio.conf.mjs`) i log mostu.
6. Przed wydaniem testuj binarkę `release`; `debug` do pisania testów.

## Pliki paczki

- `scripts/webdriver.sh` — biblioteka powłoki (`. webdriver.sh`) do mostu i surowego protokołu;
  używaj przy diagnozie i w skryptach bez wdio.
- `scripts/zbuduj-aplikacje-probna.sh` — buduje aplikację próbną, gdy nie ma żadnej do testu
  albo trzeba odróżnić błąd środowiska od błędu własnej aplikacji.
- `assets/aplikacja-probna/Cargo.toml`, `assets/aplikacja-probna/build.rs`,
  `assets/aplikacja-probna/src/main.rs` (komenda `przywitaj`), `assets/aplikacja-probna/dist/index.html`
  (przyciski z `id`, wywołanie `invoke`) — źródła aplikacji próbnej; skrypt budowy dokłada
  `tauri.conf.json` (`withGlobalTauri`, okno 800×600), `capabilities/default.json` i ikonę RGBA.
  Kopiuj jako wzorzec minimalnego projektu Tauri 2.
- `assets/wdio/wdio.conf.mjs`, `assets/wdio/test/aplikacja.e2e.mjs` — konfiguracja WebdriverIO dla
  mostu (port i binarka ze zmiennych `WD_PORT`, `APLIKACJA`, `autoXvfb: false`, zrzut przy awarii)
  i wzorcowy test; kopiuj do projektu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Maximum number of active sessions` | druga sesja na tym samym moście | jedna sesja na most; równolegle osobne porty i `XDG_DATA_HOME` |
| `Failed to execute child process … (No such file or directory)` | zła ścieżka `application` | ścieżka bezwzględna, `test -x` |
| `browserName: "MiniBrowser"` | brak `tauri:options` | zawsze `tauri:options.application` |
| pusta odpowiedź, w logu `Failed to initialize GTK` | most bez ekranu | `xvfb-run -a` |
| `Failed to match capabilities` w wdio | `browserName` w capabilities | nie podawaj `browserName` |
| `write EINVAL … local-runner` w wdio | automatyczne Xvfb wdio | `autoXvfb: false`, `env -u DISPLAY` |
| `address already in use` | poprzedni most żyje | `wd_stop` albo `ss -ltnp` i `kill` po PID |
| `invoke` nic nie zwraca | komenda poza `generate_handler!`, brak `withGlobalTauri` albo uprawnienia | `wd_js 'return typeof window.__TAURI__;'`, skill `tauri` |
| `icon … is not RGBA` przy budowie | ikona bez kanału alfa | `magick … -alpha set -define png:color-type=6 icon.png` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tauri-driver` · danaco-id-1056 · plik `SKILL.md`
