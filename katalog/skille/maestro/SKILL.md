---
name: maestro
description: "Maestro 2.10.0 — testy interfejsu (E2E) aplikacji Android, iOS i stron web z prostych plików YAML (bez kodu): stukanie, wpisywanie tekstu, asercje widoczności, przewijanie, zrzuty ekranu, nagrywanie wideo z przebiegu testu. Sięgaj po ten skill, gdy zadanie brzmi „sprawdź przepływ logowania w aplikacji”, „zrób test E2E ekranu X”, „zweryfikuj, że po kliknięciu Y pojawia się Z”, „nagraj wideo z testu aplikacji mobilnej”, albo gdy trzeba sprawdzić hierarchię widoków na ekranie urządzenia Android/iOS. WYMAGA połączonego urządzenia albo emulatora widocznego w `adb devices`/symulatora iOS — bez tego polecenie `maestro test` zawiedzie awarią „0 devices connected”; da się jednak pisać i sprawdzać składnię przepływów (`maestro check-syntax`) bez urządzenia. Test stron WWW (`-p web`) w tej piaskownicy serwera jest praktycznie zablokowany (Chrome nie startuje bez okna w tym środowisku) — do testów przeglądarki używaj **Playwright** (skill `playwright`/`playwright mcp`)."
---

# maestro — testy interfejsu Android/iOS/web z plików YAML

## 1. Do czego służy, mocne strony, kiedy NIE używać

Maestro to framework testów E2E (end-to-end) sterowany deklaratywnymi plikami YAML — bez pisania kodu
testowego w Kotlinie/Swift/JS. Jeden plik „Flow” opisuje kroki: uruchom aplikację, stuknij element, wpisz
tekst, sprawdź asercję, zrób zrzut ekranu. Wersja na serwerze: **Maestro CLI 2.10.0**
(sprawdzone: `maestro --version` → `2.10.0`), polecenie w PATH jako `maestro`.

**Mocne strony:**
- **Składnia YAML czytelna dla nieprogramisty** — przepływ logowania to dosłownie kilka linii
  (`tapOn`, `inputText`, `assertVisible`), bez kompilacji, bez frameworka testowego w kodzie aplikacji.
- **Jeden format na trzy platformy** — Android, iOS i web (Chromium) używają tej samej składni Flow;
  różnice są tylko w `appId` (identyfikator pakietu / URL) i drobnych opcjach.
- **`check-syntax` sprawdza plik BEZ urządzenia** — sprawdzone w próbie: plik z błędem wcięcia albo
  nieznanym poleceniem zwraca błąd składni natychmiast, przydatne do walidacji przed uruchomieniem
  właściwego testu (np. wygenerowanego przez agenta) — nie trzeba mieć podłączonego telefonu, żeby
  wykryć literówkę w YAML.
- **`hierarchy`** — wypisuje drzewo widoków aktualnego ekranu na podłączonym urządzeniu (ID, tekst,
  współrzędne) — pomaga ustalić selektor (`text:`, `id:`) do kolejnych kroków `tapOn`/`assertVisible`
  bez zgadywania.
- **`record`** — z pliku Flow renderuje wideo z przebiegu testu (świetne do raportu dla klienta: „test
  logowania przeszedł, tu jest nagranie”).
- **Format raportu JUnit/HTML** (`--format JUNIT`/`HTML`/`HTML-DETAILED`) — wpięcie w potok CI/dowolny
  system raportujący wyniki testów.
- **MCP wbudowane** (`maestro mcp`) — Maestro może działać jako serwer Model Context Protocol, wystawiając
  polecenia urządzenia jako narzędzia agenta (przydatne, jeśli inny agent/warstwa ma sterować urządzeniem
  bezpośrednio, bez pośrednictwa CLI).

**Kiedy NIE używać / czym zastąpić:**
- **Testy stron WWW w przeglądarce na tym serwerze** — `maestro test -p web` wymaga „urządzenia” typu
  Chromium wystawionego przez `maestro start-device --platform=web`, a to w piaskownicy tego serwera
  **kończy się awarią** (`session not created: Chrome instance exited`) niezależnie od tego, czy jest
  ustawiony `DISPLAY` — sprawdzone w próbie (patrz sekcja 6, pułapka 1). Do testów stron/aplikacji web
  używaj **`playwright`** albo **`playwright mcp`** (osobne skille) — mają natywne wsparcie dla
  `--headless`/`--no-sandbox` w tym środowisku.
- **Bez podłączonego urządzenia/emulatora Android ani symulatora iOS** — `adb devices` na tym serwerze
  zwraca puste — bez fizycznego telefonu podłączonego do USB albo działającego emulatora
  (`android-emulator`, osobny skill — na tym serwerze wymaga jeszcze konfiguracji grupy `kvm` i obrazu
  systemowego) `maestro test`/`hierarchy`/`record` na Android/iOS **nie da się wykonać end-to-end** —
  da się tylko przygotować i zweryfikować składniowo pliki Flow.
- **Testy jednostkowe/integracyjne kodu** — Maestro testuje UI z zewnątrz (jak użytkownik), nie zastępuje
  `pytest`/`vitest`/`gotestsum` do testów logiki.
- **Automatyzacja niezależna od frameworka aplikacji (np. sterowanie dowolnym oknem systemowym)** —
  Maestro rozumie hierarchię widoków aplikacji mobilnej/web, nie generycznego okna X11; do tego bliżej
  `xdotool`/`wmctrl`.

## 2. Uruchamianie na serwerze Nexusa

```
maestro --version        # 2.10.0
maestro --help           # lista podkomend
```
Polecenie `maestro` jest w PATH (`/danaco-nexus/danaco-programs/bin/maestro`). Domyślnie szuka podłączonego urządzenia
przez `adb` (Android) — potrzebuje więc `ANDROID_HOME`/`adb` w PATH tak jak inne narzędzia Android
(patrz skill `sdk`); na iOS potrzebuje `xcrun simctl` (macOS — niedostępne na tym serwerze Linux, więc
platforma iOS na tym serwerze jest wyłącznie teoretyczna/CI-zdalna).

Kluczowe podkomendy (z `maestro --help`, sprawdzone na serwerze):
- `test <flow.yaml lub katalog>` — uruchamia jeden lub wiele Flow.
- `check-syntax <flow.yaml>` — tylko walidacja składni, bez urządzenia.
- `hierarchy` — drzewo widoków aktualnego ekranu podłączonego urządzenia.
- `record <flow.yaml> [wynik.mp4]` — nagrywa wideo z przebiegu.
- `list-devices` — lokalne urządzenia dostępne dla Maestro (Android/iOS/Web), pogrupowane po platformie.
- `start-device --platform=<android|ios|web>` — startuje/tworzy urządzenie/symulator/przeglądarkę.
- `download-samples` — przykładowe aplikacje i przepływy do nauki bez własnej aplikacji.
- `mcp` — serwer MCP wystawiający polecenia Maestro jako narzędzia agenta (stdio).

Piaskownica agenta Nexusa: bez okna, tylko CPU, sieć przez pośrednika. Maestro sam nie wymaga GPU/okna do
testów Android/iOS (komunikuje się z urządzeniem/emulatorem przez `adb`/`simctl`), ale testy web wymagają
prawdziwej przeglądarki Chromium z oknem — to właśnie jest źródło blokady opisanej w sekcji 6.

## 3. Przegląd opcji istotnych w praktyce

**`maestro test` — najważniejsze opcje** (z `maestro test --help`):
- `-p, --platform=<platform>` — wybór platformy (`android`, `ios`, `web`).
- `--headless` — **tylko web**: przeglądarka bez okna (ale patrz pułapka 1 — na tym serwerze i tak
  kończy się błędem, bo Maestro nie dodaje `--no-sandbox`/nie zarządza brakiem wyświetlacza tak jak
  robi to np. Playwright).
- `--format=<NOOP|JUNIT|HTML|HTML-DETAILED>` — format raportu (domyślnie brak raportu, tylko konsola).
- `--output=<plik>` — gdzie zapisać raport.
- `-e, --env=KEY=VALUE` — zmienna dostępna w Flow jako `${KEY}` (dane logowania testowego, adresy itd.).
- `--include-tags=`/`--exclude-tags=` — selekcja podzbioru Flow po tagach zdefiniowanych w pliku.
- `-c, --continuous` — trwałe uruchamianie po każdej zmianie plików Flow (przydatne przy pisaniu testów).
- `--shard-all=N` / `--shard-split=N` — rozdzielenie testów na N podłączonych urządzeń naraz.
- `--test-output-dir=<katalog>` — artefakty (`manifest.json`, `commands.json`, zrzuty, nagrania) prosto
  do wskazanego katalogu, bez podkatalogów z znacznikiem czasu — wygodne do zbierania wyników w CI.

**Globalne flagi** (`maestro --help`): `-p/--platform`, `--udid/--device` (wybór konkretnego urządzenia
przy kilku podłączonych, lista rozdzielana przecinkami), `--verbose`.

**Podstawowe polecenia Flow YAML** (składnia pliku, nie CLI) — nagłówek + `---` + lista kroków:
```yaml
appId: pl.danaco.nexus       # identyfikator pakietu Android/iOS albo appId="chromium" dla web
---
- launchApp
- tapOn: "Zaloguj"
- inputText: "test@example.com"
- tapOn:
    id: "pole-haslo"
- inputText: "haslo123"
- tapOn: "Zaloguj się"
- assertVisible: "Panel"
- takeScreenshot: po-logowaniu
```
Najczęściej używane kroki: `launchApp`, `tapOn` (po tekście, `id:`, albo współrzędnych), `inputText`,
`assertVisible`/`assertNotVisible`, `scroll`/`scrollUntilVisible`, `back`, `wait` (`waitForAnimationToEnd`),
`takeScreenshot`, `runFlow` (osadzenie innego pliku Flow — reużywalne kroki logowania), `evalScript`
(mały skrypt JS na dane), `repeat` (pętla).

## 4. Przetestowane przepisy

Wszystkie próby w `/danaco/nexus/skille-robocze/maestro/proby/`.

### Przepis 1 — sprawdzenie składni Flow bez urządzenia
```bash
maestro check-syntax przeplyw.yaml
```
**Wynik próby:** plik z trzema krokami (`launchApp`, `tapOn`, `inputText`) → `OK` w < 1 s. Podstawowa
kontrola przed przekazaniem pliku do właściwego uruchomienia (np. wygenerowanego automatycznie) —
wychwytuje błędy wcięcia YAML i nieznane nazwy kroków, zanim cokolwiek spróbuje się połączyć z urządzeniem.

### Przepis 2 — lista lokalnych urządzeń dostępnych dla Maestro
```bash
maestro list-devices
```
**Wynik próby:** sekcja „Web” z wpisem `chromium default` — na tym serwerze BRAK sekcji Android/iOS
(bo `adb devices` jest pusty i brak symulatora iOS) — czyli lokalnie widoczna jest tylko możliwość
(teoretyczna) testów web; do Android/iOS trzeba podłączyć realne urządzenie albo uruchomić emulator.

### Przepis 3 — sprawdzenie obecności urządzeń Android przed testem
```bash
adb devices
```
**Wynik próby:** `List of devices attached` i pusta lista — na tym serwerze bez fizycznego telefonu albo
działającego emulatora `maestro test -p android ...` zawiedzie z komunikatem
`Not enough devices connected (0) to run the requested number of shards (1)`. Zawsze sprawdzaj `adb
devices` (albo `maestro list-devices`) PRZED próbą testu Android — natychmiastowa, tania kontrola,
zamiast czekać na długi timeout Maestro.

### Przepis 4 — próba testu web z headless (dokumentacja ograniczenia, nie sukces)
```bash
maestro test -p web --headless flow.yaml
```
**Wynik próby:** `Not enough devices connected (0)` — `--headless` (flaga tylko dla web) nie pomaga, bo
Maestro najpierw wymaga „urządzenia” web uruchomionego przez `start-device --platform=web`, a to na tym
serwerze kończy się `session not created: Chrome instance exited` (sprawdzone też z ustawionym
`DISPLAY=:99` — bez zmiany). Praktyczny wniosek: **testy web Maestro nie działają w tej piaskownicy** —
do stron WWW użyj `playwright`. Flow YAML dla web da się jednak pisać i sprawdzić `check-syntax` (patrz
przepis 1) — pełne wykonanie wymaga środowiska z realnym, dozwolonym uruchomieniem Chrome (np. lokalny
komputer dewelopera, nie ten serwer).

### Przepis 5 — przepływ logowania (wzorzec do dostosowania)
```yaml
# login.yaml
appId: pl.danaco.nexus
---
- launchApp
- assertVisible: "Zaloguj się"
- tapOn:
    id: "pole-login"
- inputText: "demo@danaco-group.pl"
- tapOn:
    id: "pole-haslo"
- inputText: "haslo-testowe"
- tapOn: "Zaloguj"
- extendedWaitUntil:
    visible: "Panel główny"
    timeout: 10000
```
**Status:** sprawdzone składniowo — **poprawka**: `assertVisible:` nie przyjmuje pola `timeout`
(sprawdzone: `Unknown Property: timeout at /syntax-checker:-1:-1`, kod 1) — `timeout` jest właściwością
`extendedWaitUntil:`, nie `assertVisible:`. Z `extendedWaitUntil: {visible: …, timeout: 10000}`
`maestro check-syntax login.yaml` → `OK`, kod 0 (sprawdzone ponownie). Krok NIE wykonany end-to-end
(brak urządzenia Android z zainstalowaną aplikacją Nexusa na tym serwerze). Wzorzec gotowy do użycia,
gdy dostępny będzie telefon/emulator z zainstalowanym APK — patrz skill `sdk`/`android-emulator` do
instalacji APK przez `adb`.

### Przepis 6 — reużywalny podprzepływ logowania (`runFlow`)
```yaml
# flows/logowanie.yaml — podprzepływ do wielokrotnego użycia
appId: pl.danaco.nexus
---
- tapOn: "Zaloguj się"
- inputText: "${LOGIN}"
- tapOn:
    id: "pole-haslo"
- inputText: "${PASSWORD}"
- tapOn: "Zaloguj"
```
```yaml
# test-panelu.yaml — glowny test korzystajacy z podprzeplywu
appId: pl.danaco.nexus
---
- launchApp
- runFlow: flows/logowanie.yaml
- assertVisible: "Panel główny"
- takeScreenshot: panel
```
```bash
maestro test test-panelu.yaml -e LOGIN=demo@danaco-group.pl -e PASSWORD=haslo-testowe
```
**Status:** składnia sprawdzona `check-syntax` na obu plikach → OK (< 1 s każdy). Wzorzec „logowanie jako
podprzepływ + zmienne `-e`” to standardowy sposób unikania powtórzeń w wielu testach tej samej aplikacji —
nie trzeba wklejać kroków logowania do każdego scenariusza.

### Przepis 7 — asercje po tekście vs po `id`
```yaml
- assertVisible: "Dokładny tekst na ekranie"     # dopasowanie po widocznym tekście
- assertVisible:
    id: "identyfikator_elementu"                  # dopasowanie po ID (stabilniejsze niż tekst)
- assertVisible:
    text: ".*Wynik.*"                             # dopasowanie regexem
```
**Status:** sprawdzone składniowo. W praktyce `id:` jest odporniejsze na zmiany tłumaczeń/tekstu niż
dopasowanie po `text:` — jeśli aplikacja ma nadane identyfikatory testowe (np. `testTag` we Flutter/
Compose, `accessibilityIdentifier` w SwiftUI), preferuj je.

### Przepis 8 — `hierarchy` do ustalenia selektora (procedura, nie wynik)
```bash
maestro hierarchy                 # pełne drzewo
maestro hierarchy --compact       # CSV: element_num,depth,attributes,parent_num
```
**Status:** nie wykonane (wymaga podłączonego urządzenia) — udokumentowana procedura: przy pisaniu nowego
Flow dla nieznanego ekranu, najpierw `launchApp` ręcznie/przez pierwszy krok Flow, potem `maestro
hierarchy` na żywym ekranie, żeby odczytać dokładne `id`/`text` elementów zamiast zgadywać ze zrzutu
ekranu.

### Przepis 9 — raport JUnit do CI
```bash
maestro test --format=JUNIT --output=raport.xml testy/
```
**Status:** opcja sprawdzona przez `--help` (obecna, opisana), nie wykonana end-to-end (wymaga urządzenia).
Katalog `testy/` z wieloma plikami `.yaml` — Maestro uruchamia je wszystkie i agreguje wynik do jednego
pliku JUnit XML, gotowego do wpięcia w każdy system CI odczytujący ten format.

### Przepis 10 — nagranie wideo z testu
```bash
maestro record login.yaml demo-logowania.mp4
```
**Status:** opcja sprawdzona przez `--help` (`record --local` — beta, renderowanie lokalne), nie wykonana
(wymaga urządzenia). Dobre do przekazania klientowi krótkiego nagrania „test logowania przechodzi”.

### Przepis 11 — wybór konkretnego urządzenia przy kilku podłączonych
```bash
maestro test --device "emulator-5554,emulator-5556" --shard-split 2 flows/
```
**Status:** opcja sprawdzona przez `--help`, nie wykonana (jedno urządzenie potrzebne minimum, a tu jest
zero). Przydatne, gdy trzeba przetestować kilka wariantów urządzeń naraz (różne rozmiary ekranu Android).

### Przepis 12 — Maestro jako serwer MCP
```bash
maestro mcp
```
**Status:** podkomenda potwierdzona w `maestro --help` (`mcp — Starts the Maestro MCP server...`), nie
wykonana (nie testowano integracji z klientem MCP na tym serwerze — poza zakresem tej próby). Sięgaj po
to, gdy inna warstwa agentowa ma sterować urządzeniem/testami Maestro jako zestawem narzędzi, a nie przez
wywołania CLI.

## 5. Jakość, wydajność, limity

- **Czas `check-syntax`** — natychmiastowy (< 1 s), niezależny od rozmiaru pliku Flow w rozsądnym zakresie
  (dziesiątki kroków) — sprawdzone.
- **Timeout testu na Android/iOS** bez podłączonego urządzenia kończy się szybko (kilka sekund) komunikatem
  o brakującym urządzeniu — Maestro NIE czeka długo, więc bezpiecznie wywoływać `maestro test` w skrypcie
  jako pierwszą, szybką kontrolę „czy jest urządzenie” zamiast osobnego sprawdzania `adb devices`
  (choć `adb devices` jest jeszcze szybsze i tańsze).
- **`start-device` zwraca kod wyjścia 0 nawet po awarii** — sprawdzone w próbie: `start-device
  --platform=web` wypisał pełny stack trace Selenium i mimo to zakończył proces kodem `0`. **Pułapka**:
  nie sprawdzaj samego kodu wyjścia `start-device` w skrypcie — sprawdzaj obecność urządzenia potem przez
  `maestro list-devices`/`adb devices`.
- Na tym serwerze **nie ma AVD (Android Virtual Device) skonfigurowanego** i **nie ma dostępu do grupy
  `kvm`** wymaganej przez `android-emulator` (patrz osobny skill) — więc jedyna realna droga do testów
  Android end-to-end na TYM serwerze to fizyczne urządzenie podłączone przez USB z `adb` albo zdalny
  device farm (Maestro Cloud — `maestro cloud`, wymaga konta i klucza API, nie testowane).

## 6. Pułapki i ich naprawa

1. **Testy web (`-p web`) nie startują w tej piaskownicy.** Błąd: `Could not start a new session...
   session not created: Chrome instance exited`, niezależnie od `--headless` czy ustawionego `DISPLAY`.
   Przyczyna: Maestro startuje Chrome przez ChromeDriver z własną, zaszytą listą argumentów
   (`--remote-allow-origins=*`, `--disable-search-engine-choice-screen`, `--lang=en`,
   `--password-store=basic`) — BEZ `--no-sandbox`/`--headless=new`, które w tym środowisku (proces bez
   uprawnień na tworzenie namespace'ów sandboksu Chrome) są wymagane; CLI Maestro nie daje flagi do
   dopisania własnych argumentów Chrome. **Naprawa:** nie próbuj testów web Maestro na tym serwerze —
   użyj `playwright`/`playwright mcp`, które w tym środowisku poprawnie ustawiają `--no-sandbox` i
   `--headless=new`.
2. **`Not enough devices connected (0)`** przy `maestro test -p android ...`. Przyczyna: brak fizycznego
   telefonu podłączonego przez USB i brak działającego emulatora. **Naprawa:** `adb devices` PRZED testem;
   jeśli pusto, podłącz urządzenie albo uruchom emulator (skill `android-emulator` — wymaga wcześniej
   grupy `kvm` i pobranego obrazu systemowego, na tym serwerze jeszcze nieskonfigurowane).
3. **`start-device` „kończy się sukcesem” (kod 0) mimo błędu.** Patrz sekcja 5 — sprawdzaj efekt
   (`list-devices`), nie kod wyjścia.
4. **Flow z literówką w nazwie kroku nie mówi wprost, o co chodzi, dopóki nie spróbujesz uruchomić.**
   Zawsze najpierw `maestro check-syntax` — szybkie, tanie, wychwytuje literówki i błędy wcięcia zanim
   Maestro próbuje łączyć się z urządzeniem (co jest dużo wolniejsze przy błędzie na końcu długiego Flow).
5. **`assertVisible` po `text:` zawodzi po zmianie tłumaczenia/lokalizacji aplikacji.** Preferuj `id:`
   (identyfikator testowy w kodzie aplikacji) tam, gdzie jest dostępny — patrz przepis 7.

## 7. Łączenie z innymi programami serwera

- **`sdk`/`adb`** — instalacja APK na urządzeniu/emulatorze przed testem Maestro (`adb install`), zrzuty
  logów (`adb logcat`) przy diagnozowaniu, czemu Flow nie widzi elementu.
- **`android-emulator`** — źródło „urządzenia” Android bez fizycznego telefonu (na tym serwerze wymaga
  jeszcze dopięcia grupy `kvm` i obrazu systemowego — patrz ten skill).
- **`fastlane`** — akcja `run` w Fastfile może wywołać `maestro test` jako krok w potoku budowy/wydania
  Android (np. dymny test po zbudowaniu APK, przed wysłaniem do Google Play).
- **`playwright`/`playwright mcp`** — zastępstwo dla testów web, które w Maestro są zablokowane w tej
  piaskownicy (patrz pułapka 1).
- **Weryfikacja wyniku** — raport `--format=JUNIT` do dowolnego systemu odczytującego JUnit XML;
  `--test-output-dir` zbiera zrzuty ekranu i logi komend (`commands.json`) do jednego katalogu — dobre
  do przekazania jako dowód wykonania testu.

## 8. Licencja

Maestro (mobile.dev) — kod CLI open source (Apache 2.0). Funkcje „Cloud” (`maestro cloud`,
`maestro login`, `--analyze` z AI Insights) wymagają konta Maestro Cloud i są płatne/z limitem darmowym —
nie testowane na tym serwerze (brak konta). Same testy lokalne (`maestro test` na własnym urządzeniu) nie
wymagają konta ani opłat.
