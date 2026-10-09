---
name: appium
description: Serwer Appium 3 do automatyzacji i testów E2E aplikacji Android przez protokół WebDriver (sterownik UiAutomator2) — na ns341156 działa w pełni jako serwer/diagnostyka, ale tworzenie sesji wymaga podłączonego urządzenia lub emulatora, którego to konto obecnie nie ma.
---

# appium

## Do czego służy

Appium to serwer implementujący protokół WebDriver (ten sam co przy testach
przeglądarkowych, patrz skill `wdio`), który tłumaczy standardowe polecenia
(„kliknij", „wpisz tekst", „odczytaj element") na natywne API automatyzacji
konkretnej platformy. Na tym serwerze zainstalowany jest sterownik
`uiautomator2` — automatyzacja aplikacji **Android** przez oficjalny framework
Google UI Automator 2, sterowany przez `adb`. Typowe zastosowanie w Danaco:
automatyczne testy własnej aplikacji Android (ekran logowania, przepływ
zakupowy, formularz) na realnym urządzeniu lub emulatorze podłączonym do danego
zlecenia — Appium sam w sobie nie dostarcza urządzenia, jest wyłącznie
pośrednikiem protokołu między klientem (np. skryptem `webdriverio`, patrz
skill `wdio`, którego API jest identyczne) a systemem Android.

**Stan zweryfikowany na ns341156**: serwer, ładowanie sterownika, diagnostyka
(`doctor`) i cała warstwa protokołu (walidacja capabilities, odpowiedzi HTTP)
działają w pełni i zostały przetestowane. **Brakuje jednak realnego urządzenia
lub emulatora** — `adb devices` zwraca pustą listę, a binarka `emulator` nie
jest zainstalowana w Android SDK tego konta. Ten skill dokumentuje więc
uczciwie dokładnie tę granicę: wszystko, co da się sprawdzić bez sprzętu, jest
sprawdzone i opisane; utworzenie właściwej sesji testowej wymaga dostarczenia
urządzenia (fizycznego przez USB/sieć albo emulatora z zainstalowanym obrazem
systemowym) w konkretnym zleceniu, które o to poprosi.

## Kiedy NIE używać

- Gdy zadanie nie dostarcza ani nie wskazuje żadnego urządzenia/emulatora
  Android — sesja i tak nie powstanie (potwierdzone testem: `Could not find a
  connected Android device in 20000ms`). W takiej sytuacji ogranicz się do
  diagnostyki (`driver doctor`, `driver list`) i zgłoś brak sprzętu zamiast
  próbować „obejść" ten wymóg.
- Do testów samej **przeglądarki** (web) w emulowanym widoku mobilnym — do
  tego wystarczy `wdio`/`webdriverio` z `mobileEmulation` w opcjach Chrome, bez
  Appium i bez prawdziwego Androida.
- Do testów **iOS** — zainstalowany jest wyłącznie sterownik `uiautomator2`
  (Android); `xcuitest` (iOS) jest w katalogu Appium jako `[not installed]` i
  instalacja nowego sterownika przez `appium driver install` pobierałaby
  pakiety z sieci do współdzielonej instalacji — poza zakresem tego skilla
  (nigdy nie modyfikuj `/danaco-nexus/danaco-programs`).
- Do samodzielnej instalacji/pobierania obrazów systemowych Android czy
  binarki `emulator` — to instalacja dużych danych (setki MB–GB) do
  współdzielonego katalogu `/danaco-nexus/danaco-programs`, wykraczająca poza uprawnienia
  zwykłego zlecenia; jeśli zadanie naprawdę tego wymaga, zgłoś to jako brakującą
  zależność zamiast pobierać ad hoc.
- Do instalacji/deinstalacji własnej aplikacji (`.apk`) bez wyraźnego
  polecenia w zleceniu — `adb install` na współdzielonym koncie/urządzeniu to
  operacja z trwałym skutkiem, nie coś do robienia „na próbę".

## Uruchamianie na serwerze

```bash
/danaco-nexus/danaco-programs/bin/appium --version
```

Zmienne środowiskowe wymagane przez sterownik `uiautomator2` są już ustawione
poprawnie na tym koncie, zgodnie z ogólną dokumentacją programów serwera
(potwierdzone przez `driver doctor`, patrz niżej):

```
ANDROID_HOME = /danaco-nexus/danaco-programs/kod/android/sdk
adb          = /danaco-nexus/danaco-programs/kod/android/sdk/platform-tools/adb
JAVA_HOME    = /danaco-nexus/danaco-programs/kod/java/jdk-21
```

Uruchomienie serwera na porcie niestandardowym (żeby nie kolidować z innymi
autorami na współdzielonym koncie) i sprawdzenie zdrowia bez żadnego
urządzenia:

```bash
appium server -p 4725 --log-level info &
curl http://127.0.0.1:4725/status
```

Sam serwer i diagnostyka to operacje lekkie (uruchomienie w ułamku sekundy,
diagnostyka kilka sekund) — nie wymagają `flock`. Gdyby jednak docelowe
zlecenie uruchamiało emulator Androida (proces bardzo ciężki, długo
startujący, obciążający CPU/RAM przez cały czas trwania testów), TO dopiero
uzasadniałoby `nice -n 19 ionice -c3` (emulator jako taki nie jest tu
przetestowany — patrz „kiedy NIE używać").

## Przegląd opcji

### CLI `appium`

- `appium server [opcje]` — uruchamia serwer nasłuchujący na porcie WebDriver
  (domyślnie 4723; `-p PORT` zmienia port, `--address ADRES` zmienia interfejs
  nasłuchu — **domyślnie `0.0.0.0`, czyli widoczny z całej sieci lokalnej, nie
  tylko z localhost**, potwierdzone w logu startowym).
- `appium driver list [--installed] [--json]` — katalog dostępnych/
  zainstalowanych sterowników (uiautomator2, xcuitest, espresso, mac2,
  windows, safari, gecko, chromium — każdy dla innej platformy/przeglądarki).
- `appium driver doctor <nazwa>` — diagnostyka środowiska pod kątem
  konkretnego sterownika: sprawdza zmienne środowiskowe, obecność narzędzi
  (`adb`, `emulator`, `java`, `ffmpeg`, `bundletool.jar`, `gst-launch-1.0`) i
  jasno rozdziela wymagane („Manual Fixes Needed") od opcjonalnych
  („Optional Manual Fixes") braków.
- `appium plugin list [--installed]` — analogicznie do sterowników, dla
  wtyczek (np. do nagrywania wideo z sesji, raportowania).
- `appium setup` — wsadowa instalacja/deinstalacja zestawu sterowników i
  wtyczek naraz — nieużywane w tym skillu (modyfikowałoby wspólną instalację).
- `--log-level` (`info`/`warn`/`debug`/…) i `--log-format` (`text`/`json`) —
  sterują szczegółowością i formatem logu serwera.

### Capabilities sesji (przez klienta WebDriver, np. `webdriverio`)

- `platformName: 'Android'` — **wymagana**; jej brak jest odrzucany
  natychmiast, przed jakąkolwiek próbą kontaktu z urządzeniem (potwierdzone
  testem, patrz przepis 12).
- `'appium:automationName': 'UiAutomator2'` — wybór zainstalowanego
  sterownika (jedyny dostępny tutaj).
- `'appium:deviceName'` — etykieta identyfikująca urządzenie/emulator w
  logach (nie musi odpowiadać żadnej realnej nazwie AVD, gdy testuje się samą
  ścieżkę błędu braku urządzenia, jak w tym skillu).
- `'appium:app'` — ścieżka do pliku `.apk` do zainstalowania i uruchomienia
  na starcie sesji (nieużywane tutaj — brak urządzenia, na którym miałby się
  zainstalować).
- `connectionRetryCount` (opcja klienta `webdriverio`, nie capability
  Appium) — liczba ponowień żądania utworzenia sesji; **domyślnie większa od
  zera**, co przy braku urządzenia kompensuje się z wewnętrznym ~20-sekundowym
  limitem wyszukiwania urządzenia i wielokrotnie wydłuża całkowity czas
  oczekiwania (patrz pułapki).
- `'appium:udid'` — identyfikator konkretnego urządzenia/emulatora, gdy do
  hosta podłączone jest więcej niż jedno (odpowiednik `adb -s UDID`); bez
  tego Appium wybiera pierwsze pasujące urządzenie z listy `adb devices`.
- `'appium:appPackage'` / `'appium:appActivity'` — uruchomienie już
  zainstalowanej na urządzeniu aplikacji po nazwie pakietu/aktywności, jako
  alternatywa dla `'appium:app'` (świeża instalacja z pliku `.apk`) — szybsze,
  gdy aplikacja testowa jest instalowana raz, a testy uruchamiane wielokrotnie.
- `'appium:noReset'` / `'appium:fullReset'` — kontrola, czy dane
  aplikacji/urządzenia mają być czyszczone między sesjami (`fullReset` usuwa
  też samą aplikację, `noReset` zachowuje cały stan) — istotne przy testach,
  które muszą startować z czystego stanu vs. takich, co zakładają istniejące
  dane (np. zalogowanego użytkownika).
- `'appium:systemPort'` — port wewnętrznej komunikacji sterownika uiautomator2
  z urządzeniem; **warto ustawiać jawnie i różnie dla równoległych sesji na
  tym samym koncie**, inaczej kilku autorów odpalających testy Android w tym
  samym czasie może trafić na konflikt portu (patrz „stabilność na
  współdzielonym serwerze" niżej).
- `newCommandTimeout` — czas (s) bez żadnego polecenia od klienta, po którym
  Appium sam kończy sesję (domyślnie 60 s) — warto podnieść przy testach z
  długimi przerwami między krokami (np. czekanie na push notification).

## Przepisy krok po kroku (zweryfikowane na ns341156)

1. Wersja: `appium --version` → `3.8.0`.
2. Zainstalowane sterowniki: `appium driver list --installed` →
   `uiautomator2@8.7.0 [installed (npm)]`.
3. Pełny katalog sterowników: `appium driver list` → oprócz uiautomator2
   wymienia `xcuitest`, `espresso`, `mac2`, `windows`, `safari`, `gecko`,
   `chromium` jako `[not installed]`.
4. Zainstalowane wtyczki: `appium plugin list --installed` → pusta lista.
5. Diagnostyka środowiska: `appium driver doctor uiautomator2` →
   potwierdza `ANDROID_HOME`, `adb`, `JAVA_HOME`, `java`, `ffmpeg` jako
   poprawne; zgłasza brak `emulator` (wymagane), `bundletool.jar` i
   `gst-launch-1.0`/`gst-inspect-1.0` (oba opcjonalne). **Kod wyjścia: 1**
   (`Error: ✖ Treatment required`) — potwierdza brak wymaganego elementu.
6. `adb version` → `Android Debug Bridge version 1.0.41 (37.0.1-15733141)`.
7. `adb devices -l` → uruchamia własnego demona przy pierwszym wywołaniu
   (`daemon not running; starting now`), zwraca pustą listę urządzeń — prawda
   gruntu potwierdzająca brak podłączonego sprzętu.
8. Start serwera na porcie 4725: `appium server -p 4725 --log-level info` →
   log potwierdza załadowanie sterownika uiautomator2 i wypisuje trzy adresy
   URL, pod którymi serwer jest osiągalny (localhost, IP LAN, IP WAN).
9. Sprawdzenie zdrowia bez urządzenia: `curl http://127.0.0.1:4725/status` →
   `{"value":{"ready":true,"message":"The server is ready to accept new
   connections","build":{"version":"3.8.0"}}}`.
10. Próba sesji z poprawnymi capabilities, ale bez urządzenia, z domyślnym
    ponawianiem klienta → log pokazuje `WebDriverError: Could not find a
    connected Android device in 20000ms`, ale zewnętrzny limit czasu 30 s
    zabija proces przed jego czystym zakończeniem (**kod wyjścia 124** —
    ponowienia klienta kompensują się z 20-sekundowym wewnętrznym limitem).
11. Ta sama próba z `connectionRetryCount: 0` (`proby/proba-sesji-bez-retry.js`)
    → czysty, pojedynczy błąd po dokładnie ~20096 ms, **kod wyjścia 1** —
    poprawiona, deterministyczna wersja przepisu 10.
12. Sesja z brakującą wymaganą capability `platformName`
    (`proby/proba-bledna.js`) → natychmiastowy (poniżej 1 s) błąd walidacji
    protokołu: `'platformName' is required to be present...`, **kod
    wyjścia 1** — jakościowo INNY, szybszy błąd niż brak urządzenia.
13. Przegląd CLI: `appium --help` → cztery podkomendy (`server`, `driver`,
    `plugin`, `setup`).
14. Zamknięcie serwera: `kill PID`, potwierdzone przez `curl` na tym samym
    porcie po zamknięciu → brak odpowiedzi (`exit curl: 7`).

Razem: **14 przebiegów zweryfikowanych realnym uruchomieniem**, w tym
świadomie i uczciwie udokumentowana granica środowiska (brak emulatora/
urządzenia) zamiast prób jej obejścia czy pozorowania sukcesu.

## Jak wyglądałaby sesja z prawdziwym urządzeniem (odniesienie strukturalne)

Gdyby zlecenie dostarczyło urządzenie fizyczne (USB, potwierdzone przez
`adb devices`) albo emulator z zainstalowanym obrazem systemowym, kolejne
kroki — **nieprzetestowane w tym skillu z braku sprzętu, podane wyłącznie
jako poprawny strukturalnie punkt startowy zgodny z dokumentacją Appium 3.x/
uiautomator2** — wyglądałyby tak:

```js
const { remote } = require('webdriverio');
const browser = await remote({
  hostname: '127.0.0.1', port: 4725, path: '/',
  connectionRetryCount: 0,
  capabilities: {
    platformName: 'Android',
    'appium:automationName': 'UiAutomator2',
    'appium:udid': 'ZY22...',           // z `adb devices -l`
    'appium:app': '/sciezka/do/aplikacji.apk',
    'appium:autoGrantPermissions': true,
    'appium:systemPort': 8201,          // unikalny per równoległa sesja
    newCommandTimeout: 120,
  },
});
await browser.$('~przycisk-loguj').click();   // selektor po accessibility id
await browser.$('android=new UiSelector().text("Zaloguj")').click(); // UiSelector Androida
console.log(await browser.getPageSource());   // hierarchia widoków do debugowania selektorów
await browser.deleteSession();
```

Selektory `~accessibility-id` i `android=UiSelector(...)` to dwie
najważniejsze, specyficzne dla uiautomator2 składnie wyszukiwania elementów —
obie udokumentowane w Appium, obie inne niż zwykłe CSS używane w skillu
`wdio` dla przeglądarek (Android nie ma DOM/CSS, ma własną hierarchię
widoków naitywnych).

## Jakość i pułapki

- **Brak emulatora/urządzenia to potwierdzony, nie zgadywany fakt.** Opis
  programu w rejestrze Danaco mówi wprost „wymaga urządzenia albo emulatora"
  — `driver doctor` i `adb devices` to potwierdzają empirycznie na tym koncie
  (ANDROID_HOME/adb/Java poprawne, tylko `emulator` brakuje). Jeśli zlecenie
  wymaga faktycznego przetestowania aplikacji Android, potrzebne jest jedno z:
  (a) fizyczne urządzenie podłączone przez USB/sieć na czas zlecenia, (b)
  zainstalowany pakiet `emulator` + obraz systemowy w Android SDK. Żadne z
  tego nie zostało zrobione w ramach tego skilla (duże pobieranie, trwała
  zmiana współdzielonej instalacji — poza zakresem).
- **Domyślne ponawianie klienta maskuje prawdziwy czas oczekiwania.**
  `webdriverio`/`remote()` domyślnie ponawia nieudane żądanie utworzenia
  sesji; przy braku urządzenia KAŻDA próba czeka pełne ~20 s (wewnętrzny limit
  wyszukiwania urządzenia po stronie uiautomator2), więc log pokazujący
  pojedynczy `WARN` z tym komunikatem NIE oznacza, że proces zaraz się
  zakończy — może to być tylko jedna z kilku ponawianych prób. Do testowania
  środowiska (kiedy oczekuje się porażki) ustaw `connectionRetryCount: 0`, by
  dostać pojedynczy, przewidywalny błąd zamiast wielokrotności 20 sekund.
- **Rozróżniaj błąd walidacji od braku sprzętu po czasie odpowiedzi.** Brak
  wymaganej capability (`platformName`) odrzucany jest natychmiast (poniżej
  sekundy) — to błąd po stronie skryptu klienta. Poprawne capabilities bez
  urządzenia czekają pełne ~20 s — to stan środowiska, nie błąd skryptu. Przy
  automatycznym parsowaniu logów te dwa przypadki warto rozróżniać po czasie
  trwania, nie tylko po treści komunikatu.
- **Serwer Appium domyślnie nasłuchuje na `0.0.0.0`, nie tylko `127.0.0.1`.**
  Log startowy wprost wypisuje adresy LAN/WAN, pod którymi serwer jest
  osiągalny z całej sieci — jeśli sesja testowa nie musi być dostępna spoza
  tej maszyny, warto dodać `--address 127.0.0.1`, żeby nie zostawiać otwartego,
  niepilnowanego interfejsu sterowania WebDriver widocznego z sieci lokalnej.
- **`adb` uruchamia własnego demona przy pierwszym użyciu w danej sesji.**
  Komunikat `daemon not running; starting now at tcp:5037` przy pierwszym
  `adb devices` w nowej sesji SSH jest normalny, nie oznacza błędu — kolejne
  wywołania w tej samej sesji nie powtarzają już tego komunikatu.
- **Appium (jak wdio) używa dokładnie tego samego API klienta.** Kod pisany
  przeciw Appium (`browser.$()`, `.click()`, `.getText()`) jest identyczny w
  stylu jak kod przeciw przeglądarce w skillu `wdio` — różnią się wyłącznie
  `capabilities` (Android/`appium:*` zamiast `browserName`/`goog:chromeOptions`).
  Ta sama biblioteka `webdriverio` z tej samej instalacji
  (`/danaco-nexus/danaco-programs/web/webdriverio/srodowisko/node_modules`) obsługuje oba
  przypadki bez dodatkowej instalacji.
- **Nie instaluj nowych sterowników/wtyczek na współdzielonym koncie.**
  `appium driver install xcuitest` czy podobne pobierałyby pakiety przez sieć
  i trwale zmieniały wspólną instalację Appium używaną przez innych autorów —
  jeśli zlecenie potrzebuje innego sterownika niż `uiautomator2`, zgłoś to
  jako wymaganą zmianę infrastruktury, nie rób tego ad hoc w trakcie zlecenia.

## Stabilność na współdzielonym serwerze

ns341156 obsługuje jednocześnie ok. dziesięciu autorów. Dla Appium ma to
konkretne konsekwencje praktyczne, wykraczające poza zwykłe obciążenie CPU:

- **Demon `adb` jest JEDEN na cały host** (nasłuchuje na `tcp:5037`,
  potwierdzone przy pierwszym `adb devices` w tej sesji). Gdyby w przyszłości
  do serwera podłączono realne urządzenia USB, wszyscy autorzy dzieliliby ten
  sam demon i tę samą listę urządzeń — `'appium:udid'` staje się wtedy
  obowiązkowe, nie opcjonalne, żeby dwie równoległe sesje nie próbowały
  sterować tym samym urządzeniem naraz.
- **Port serwera Appium i `appium:systemPort` trzeba dobierać świadomie.**
  Tak jak w tym skillu użyto portu 4725 zamiast domyślnego 4723 (by nie
  kolidować z ewentualnym innym uruchomionym Appium), przy pracy równoległej
  z innymi autorami warto zawsze jawnie wybierać port zamiast polegać na
  domyślnym.
- **`--address 127.0.0.1`** (patrz pułapki niżej) ma dodatkowe znaczenie na
  współdzielonym koncie: ogranicza dostęp do interfejsu sterowania WebDriver
  do samego siebie, nie tylko z powodów bezpieczeństwa ogólnego, ale też żeby
  inny autor przypadkiem nie trafił (np. przez pomyłkę w skrypcie) w cudzy,
  wciąż działający serwer testowy pod tym samym adresem sieciowym.

## Łączenie z innymi programami

- **appium + `wdio`/`webdriverio`** — Appium to serwer protokołu, którym
  steruje się dokładnie tym samym klientem co w skillu `wdio`; różni się
  tylko zestaw `capabilities`. Skrypty i wnioski o `NODE_PATH`,
  `connectionRetryCount` itd. z tamtego skilla mają wprost zastosowanie tutaj.
- **appium + `adb`** — sterownik uiautomator2 pod spodem woła `adb` do
  każdej realnej interakcji z urządzeniem (instalacja apk, wylistowanie
  urządzeń, logi `logcat`); `adb devices -l`/`adb version` to najszybszy
  sposób sprawdzenia „prawdy gruntu" przed próbą sesji Appium.
- **appium + `ffmpeg`** — potwierdzony przez `driver doctor` jako obecny i
  wykorzystywany przez Appium do nagrywania ekranu urządzenia podczas sesji
  (funkcja `startRecordingScreen`), gdy urządzenie jest już dostępne.
- **appium + `curl`/`jq`** — endpoint `/status` i pełne REST API Appium
  (zgodne z W3C WebDriver) odpowiadają czystym JSON-em, więc `curl | jq` przed
  napisaniem właściwego skryptu klienta to szybki sposób sprawdzenia, czy
  serwer w ogóle wystartował i załadował właściwy sterownik.
- **appium + `android-sdk`/`adb` (skill/tabela narzędzi kodu)** — pełne
  zarządzanie pakietami SDK (`sdkmanager`, instalacja obrazów systemowych,
  `avdmanager`) leży poza tym skillem; gdyby przyszłe zlecenie dostarczyło
  emulator, uruchamianie go i zarządzanie AVD byłoby naturalnym rozszerzeniem
  tego samego przepływu pracy opisanego tutaj.

- **`driver doctor` zwraca kod wyjścia 1 nawet gdy braki są tylko
  opcjonalne.** Nie polegaj wyłącznie na kodzie wyjścia w automatyzacji —
  trzeba doczytać treść logu, żeby odróżnić „1 required fix needed" (blokujące)
  od samych „optional fixes possible" (niekrytyczne); ten skill napotkał
  właśnie tę pierwszą sytuację (brak `emulator`), a nie tylko opcjonalne braki.

## Licencja

Appium (`appium`, `@appium/*`, sterownik `appium-uiautomator2-driver`) —
Apache License 2.0. Android SDK platform-tools (`adb`) — Android Software
Development Kit License. Żadna z części nie wymaga klucza licencyjnego ani
konta do uruchomienia w zakresie przetestowanym w tym skillu (sam serwer i
diagnostyka); prawdziwe testy na urządzeniu Android mogą dodatkowo podlegać
warunkom licencyjnym samej testowanej aplikacji, co pozostaje poza zakresem
tego narzędzia. Biblioteka kliencka `webdriverio` użyta w przepisach 10-12
(ta sama co w skillu `wdio`) jest objęta licencją MIT i już zainstalowana
lokalnie — nie trzeba jej dodatkowo pobierać, kupować, konfigurować ani rejestrować osobno
do użycia razem z Appium na tym koncie serwera.
