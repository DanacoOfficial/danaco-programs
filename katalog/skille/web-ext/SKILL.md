---
name: web-ext
description: "web-ext 10.7 (Mozilla) — lint, budowanie ZIP i podpisywanie rozszerzeń przeglądarki WebExtension (Firefox i Chrome/Edge z jednego kodu, Manifest V3 i V2). Użyj, gdy pada „sprawdź rozszerzenie przed publikacją w AMO / Chrome Web Store”, „spakuj rozszerzenie”, „migracja Manifest V2 na V3”, „czemu sklep odrzuca dodatek”, „podpisz dodatek do instalacji poza sklepem”. Uczy budowy manifestu działającego w obu przeglądarkach (background: service_worker + scripts, gecko.id, data_collection_permissions, minimalne uprawnienia), reguł bezpieczeństwa wykrywanych przez lint (innerHTML, eval, zdalne skrypty), bramki CI na JSON, kontroli zawartości paczki i testu załadowania w Chrome for Testing bez okna. Wysyłka do Chrome Web Store: chrome-webstore-upload; testy E2E stron: playwright."
license: MPL-2.0 (Mozilla Public License 2.0) — bez ograniczeń użycia komercyjnego.
---

# web-ext — lint, budowanie i podpisywanie rozszerzeń przeglądarki

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`web-ext` to narzędzie Mozilli do rozszerzeń w formacie WebExtension (`manifest.json` + skrypty) —
tego samego, którego używają Firefox, Chrome, Edge i inne przeglądarki na Chromium. Podkomendy:
`lint` (ten sam silnik `addons-linter`, którym AMO sprawdza każde zgłoszenie), `build` (ZIP gotowy do
wgrania), `sign` (podpis Mozilli — wymaga kluczy), `run` (prawdziwy Firefox z przeładowaniem — do pracy
z oknem), `dump-config`, `docs`.

Kiedy sięgać:
- przed każdą publikacją albo przekazaniem rozszerzenia klientowi — `lint` jako bramka;
- pakowanie do ZIP (AMO, Chrome Web Store, Edge Add-ons przyjmują ten sam ZIP);
- migracja V2 → V3 i wspólny manifest Firefox + Chrome;
- podpis do instalacji poza AMO (`sign --channel unlisted`).

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| wysyłka paczki do Chrome Web Store | `chrome-webstore-upload` | API sklepu Google |
| test działania rozszerzenia w Chromium | `chrome` (Chrome for Testing, przepis 7), `playwright` | `web-ext run` wymaga okna |
| jakość samego JS (błędy logiki, styl) | `eslint` | lint web-ext sprawdza manifest, politykę i niebezpieczne wzorce, nie logikę |
| automatyzacja stron WWW | `playwright` | rozszerzenie to nie test E2E |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `web-ext` w `/danaco-nexus/danaco-programs/bin` |
| Wersja | `web-ext --version` → `10.7.0` |
| Sieć | `lint`, `build`, `dump-config` — offline; `sign` — API addons.mozilla.org |
| Czas | `lint` małego rozszerzenia 0,6–1 s, `build` 0,3 s |
| Materiały | `references/szablon-mv3/` — sprawdzony szablon (lint 0 błędów, ładuje się w Chrome), `references/kody-bledow-i-v2-v3.md` |

Opcje można ustawiać zmiennymi `WEB_EXT_*` (np. `WEB_EXT_SOURCE_DIR`) albo plikiem
`web-ext-config.mjs` w katalogu projektu; `web-ext dump-config` pokazuje wynikową konfigurację.

## 3. Wiedza dziedzinowa: co odróżnia dobre rozszerzenie

**Manifest V3 w obu przeglądarkach.** Chrome przyjmuje w MV3 tylko `background.service_worker`; Firefox
MV3 go **ignoruje** i potrzebuje `background.scripts` (błąd `BACKGROUND_SERVICE_WORKER_NOFALLBACK`, gdy
jest tylko `service_worker`). Wspólny manifest podaje oba wskazania na ten sam plik:

```json
"background": { "service_worker": "bg.js", "scripts": ["bg.js"] }
```

Lint zostawi wtedy jedno ostrzeżenie `BACKGROUND_SERVICE_WORKER_IGNORED` (oczekiwane), a Chrome for
Testing 153 załadował taki manifest i uruchomił `bg.js` jako service worker (przepis 7). Kod tła musi
działać jako service worker: **bez DOM, bez trwałego stanu w zmiennych** (worker jest usypiany) — stan
trzymaj w `chrome.storage`.

**Pola wymagane przez Firefox:**
- `browser_specific_settings.gecko.id` (np. `notatki@firma.pl`) — w MV3 brak to błąd `ADDON_ID_REQUIRED`
  (w V2 tylko ostrzeżenie `MISSING_ADDON_ID`);
- `browser_specific_settings.gecko.data_collection_permissions` — deklaracja zbierania danych
  (`{"required": ["none"]}`, gdy nic nie zbierasz); obsługiwane od Firefoksa 140 (desktop) i 142
  (Android) — przy niższym `strict_min_version` lint ostrzega `KEY_FIREFOX_ANDROID_UNSUPPORTED_BY_MIN_VERSION`;
  ustaw `gecko.strict_min_version: "140.0"` i `gecko_android.strict_min_version: "142.0"`.

**Uprawnienia — najmniej, ile się da.** Każde uprawnienie to ostrzeżenie przy instalacji i powód
dłuższej recenzji. Zasady:
- adresy stron (`https://…/*`, `<all_urls>`) wyłącznie w `host_permissions` — w `permissions` lint
  zgłasza `MANIFEST_PERMISSIONS: Invalid permissions "<all_urls>"`;
- zamiast `tabs` + `<all_urls>` zwykle wystarczy `activeTab` (dostęp do bieżącej karty po kliknięciu)
  + `scripting`;
- `content_scripts.matches` zawężone do domen klienta, nie `<all_urls>`.

**Bezpieczeństwo kodu (lint to wykrywa, sklep odrzuci):**

| Wzorzec | Kod lintu | Poprawka |
|---|---|---|
| `el.innerHTML = tekst` / `+=` | `UNSAFE_VAR_ASSIGNMENT` | `textContent`, `createElement` + `append` |
| `eval(...)` | `DANGEROUS_EVAL` | dane w JSON, logika w kodzie |
| `setTimeout("kod", …)` | `NO_IMPLIED_EVAL` | `setTimeout(() => …, …)` |
| `<script src="https://cdn…">` | `REMOTE_SCRIPT` | biblioteka w paczce (MV3 zakazuje zdalnego kodu) |

**Paczka:** tylko pliki potrzebne w czasie działania; ikony co najmniej 48 i 128 px (`icons`); wersja
1–4 liczb (`1.0.0`), bez liter (`VERSION_FORMAT_INVALID`). Gdy kod jest minifikowany/budowany (webpack,
Vite), AMO wymaga osobno źródeł do recenzji (`sign --upload-source-code`).

## 4. Przegląd podkomend i opcji

| Polecenie | Ważne opcje |
|---|---|
| `lint -s KAT` | `--output json`, `--warnings-as-errors` (`-w`), `--self-hosted` (bez wymogów AMO), `--privileged`, `--ignore-files` |
| `build -s KAT -a DIST` | `-o/--overwrite-dest`, `--ignore-files wzorce…`, `-n` nazwa pliku |
| `sign -s KAT` | `--channel listed\|unlisted` (wymagane), `--api-key`, `--api-secret`, `--upload-source-code`, `--approval-timeout` |
| `run` | `--target firefox-desktop\|chromium`, `--firefox`, `--chromium-binary` — wymaga okna |
| `dump-config` | wynikowa konfiguracja (flagi + `WEB_EXT_*` + plik konfiguracyjny) |

Kod wyjścia `lint`: 0 = brak błędów (ostrzeżenia nie zmieniają kodu), 1 = są błędy; z `-w` ostrzeżenia
też dają 1 (sprawdzone).

## 5. Klucze do `sign`

`--api-key` (JWT issuer) i `--api-secret` z konta dewelopera AMO to sekrety klienta: tylko ze zmiennych
środowiskowych zadania albo pliku wskazanego zmienną, nigdy w poleceniu zapisanym w skrypcie, w logu
ani w odpowiedzi. Bez kluczy wykonuj `lint` i `build`, a `sign` oznacz „nie wykonano — brak kluczy”.
`sign` bez `--channel` kończy się błędem `Brak wymaganego argumentu: channel` (sprawdzone).
`unlisted` = podpis do dystrybucji własnej (strona firmy, wdrożenie w firmie), `listed` = publikacja w
katalogu AMO z recenzją.

## 6. Przepisy krok po kroku (sprawdzone 02.10.2026)

### Przepis 1. Lint jako bramka — wynik JSON

```bash
web-ext lint -s ext --output json > lint.json; echo "kod=$?"
jq '.summary' lint.json                 # {"errors":1,"notices":0,"warnings":7}
jq -r '.errors[],.warnings[] | "\(.code) \(.file): \(.message)"' lint.json
```

Rozszerzenie z typowymi błędami (uprawnienia `<all_urls>` w `permissions`, tylko `service_worker`,
`innerHTML`, `eval`, `setTimeout` z napisem, zdalny skrypt w popupie) dało w 0,6 s: 1 błąd
(`BACKGROUND_SERVICE_WORKER_NOFALLBACK`) i 7 ostrzeżeń (`MANIFEST_PERMISSIONS`,
`MISSING_DATA_COLLECTION_PERMISSIONS`, `NO_IMPLIED_EVAL`, 2× `UNSAFE_VAR_ASSIGNMENT`, `REMOTE_SCRIPT`,
`DANGEROUS_EVAL`). Kod wyjścia przekierowuj do pliku, nie przez potok (`| tail` podmieni kod).

### Przepis 2. Naprawa do zera błędów (szablon)

Poprawki według tabel z sekcji 3: `background` z `service_worker` + `scripts`, `activeTab` +
`scripting`, `host_permissions` zawężone do domeny, `data_collection_permissions`, `gecko_android`,
`textContent` zamiast `innerHTML`, funkcja w `setTimeout`, bez `eval` i zdalnych skryptów, ikony 48/128.
Wynik: **0 błędów, 1 oczekiwane ostrzeżenie** (`BACKGROUND_SERVICE_WORKER_IGNORED`). Gotowy zestaw:

```bash
cp -r /danaco-nexus/danaco-programs/katalog/skille/web-ext/references/szablon-mv3 moje-rozszerzenie
web-ext lint -s moje-rozszerzenie
```

### Przepis 3. Bramka zerowej tolerancji przed publikacją

```bash
web-ext lint -s ext -w > lint.txt 2>&1; echo "kod=$?"
```

Manifest z samym ostrzeżeniem: bez `-w` kod 0, z `-w` kod 1. W bramce CI dla wspólnego manifestu
Firefox+Chrome nie używaj `-w` (oczekiwane `BACKGROUND_SERVICE_WORKER_IGNORED` zablokuje), tylko
sprawdzaj listę kodów:

```bash
web-ext lint -s ext --output json > l.json
jq -e '[.errors[], .warnings[] | select(.code != "BACKGROUND_SERVICE_WORKER_IGNORED")] | length == 0' l.json
```

### Przepis 4. Budowanie paczki i kontrola zawartości

```bash
web-ext build -s ext -a dist -o
# Your web extension is ready: dist/nexus_notatki-1.0.0.zip
unzip -l dist/*.zip
```

Nazwa z `name` i `version` (małe litery, spacje → `_`). Sprawdzone, co trafia do ZIP: pliki i katalogi
z kropką (`.git`, `.env`) oraz `node_modules` są pomijane domyślnie; **`README.md`, `src/`, testy
(`*.spec.js`) — trafiają**. Wyklucz je jawnie:

```bash
web-ext build -s ext -a dist -o --ignore-files 'README.md' 'src/**'
```

(pusty katalog `src/` może zostać jako wpis w ZIP — nieszkodliwy). Zawsze przejrzyj `unzip -l` przed
wysyłką: sekrety i pliki źródłowe w paczce to częsty powód odrzucenia i wycieku.

### Przepis 5. Migracja V2 → V3 — lista kontrolna

| V2 | V3 |
|---|---|
| `browser_action` / `page_action` | `action` |
| `background.scripts` / `persistent` | `service_worker` (+ `scripts` dla Firefoksa) |
| adresy w `permissions` | `host_permissions` |
| `content_security_policy`: napis | obiekt `{ "extension_pages": "…" }` |
| `web_accessible_resources`: lista | lista obiektów `{ "resources": […], "matches": […] }` |
| `chrome.tabs.executeScript` | `chrome.scripting.executeScript` (+ uprawnienie `scripting`) |

Po zmianie manifestu przejrzyj kod tła: stan w zmiennych globalnych znika przy uśpieniu workera,
`window`/`document` w tle nie istnieją, długie `setInterval` zastąp `chrome.alarms`. Lint tego nie
wykryje — to przegląd ręczny.

### Przepis 6. Dystrybucja poza AMO bez wymogów sklepu

```bash
web-ext lint -s ext --self-hosted
```

Pomija wymagania specyficzne dla katalogu AMO, struktura i bezpieczeństwo są nadal sprawdzane.

### Przepis 7. Test załadowania w Chrome for Testing (bez okna)

```bash
P=10010   # port z puli zadania, tylko 127.0.0.1
mkdir -p "$TMPDIR/prof-ext"
timeout 40 chrome --headless=new --no-sandbox --user-data-dir="$TMPDIR/prof-ext" \
  --remote-debugging-address=127.0.0.1 --remote-debugging-port=$P \
  --load-extension="$PWD/ext" --disable-extensions-except="$PWD/ext" about:blank >chrome.log 2>&1 &
sleep 8
curl -s http://127.0.0.1:$P/json/list | jq -r '.[] | select(.type=="service_worker") | .url'
# chrome-extension://lgplamgipbeleoofomolobkkmadimaon/bg.js   ← nasz service worker działa
kill %1
```

Obecność `chrome-extension://…/bg.js` jako `service_worker` potwierdza, że Chrome przyjął manifest i
uruchomił tło. Brak wpisu = błąd manifestu albo wyjątek w `bg.js`. Błędy D-Bus i GCM w `chrome.log` są
nieszkodliwe. Chrome for Testing (`chrome`, wersja 153) przyjmuje `--load-extension` (sprawdzone); w zwykłym,
markowym Chrome Google wyłączyło tę flagę od wersji 137 (informacja Google, tu niesprawdzalna — na
serwerze jest tylko Chrome for Testing). Dalsze testy (popup, content script na stronie) — `playwright` z
`launchPersistentContext` i tymi samymi flagami.

### Przepis 8. Podpis do dystrybucji własnej (z kluczami klienta)

```bash
web-ext sign -s ext -a dist --channel unlisted \
  --api-key="$AMO_API_KEY" --api-secret="$AMO_API_SECRET" --approval-timeout 300000
```

Wynik: podpisany `.xpi` w `dist/`. Nie testowane z prawdziwymi kluczami (brak konta) — sprawdzono tylko
wymóg `--channel`. Kod budowany/minifikowany: dodaj `--upload-source-code źródła.zip`.

## 7. Pułapki

- **Tylko `service_worker` w MV3** — Firefox go nie uruchomi (błąd), tylko `scripts` — Chrome odrzuci.
  Oba naraz.
- **`<all_urls>` w `permissions`** — przenieś do `host_permissions` i zawęź.
- **`data_collection_permissions` a minimalna wersja** — ostrzeżenie dla Androida poniżej 142.
- **`README.md`, `src/` w paczce** — `--ignore-files`.
- **Kod wyjścia przez potok** — `web-ext lint … | tail` zwraca kod `tail`; zapisz wynik do pliku.
- **`web-ext run`** uruchamia przeglądarkę z oknem — na serwerze bez sensu i zostawia procesy; do testu
  użyj przepisu 7.
- **Lint nie sprawdza logiki JS** ani zgodności kodu tła z modelem service workera.

## 8. Łączenie z innymi programami i weryfikacja

- `jq` — bramka na wyniku JSON (przepisy 1, 3); `unzip -l` — zawartość paczki (przepis 4).
- `eslint` — jakość JS; `chrome`/`playwright` — test załadowania i działania (przepis 7).
- `chrome-webstore-upload` — wysyłka tej samej paczki ZIP do Chrome Web Store.
- `magick` — ikony 48/128 px z logo (`magick logo.png -resize 128x128 icons/128.png`).
- Kontrola końcowa: lint bez błędów (i bez ostrzeżeń poza oczekiwanym), ZIP bez zbędnych plików,
  service worker widoczny w Chrome, `gecko.id` stały między wersjami (zmiana ID = nowe rozszerzenie).

## 9. Licencja

web-ext — MPL-2.0. Licencja nie obejmuje rozszerzeń budowanych narzędziem.
