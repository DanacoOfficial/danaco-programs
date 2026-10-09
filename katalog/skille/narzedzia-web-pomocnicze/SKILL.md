---
name: narzedzia-web-pomocnicze
description: "Pięć niezależnych narzędzi pomocniczych do wytwarzania stron/aplikacji webowych — pwabuilder (szkielet i budowa Progresywnej Aplikacji Webowej z manifestem i Service Workerem), chrome-webstore-upload (publikacja rozszerzenia w Chrome Web Store), decap-server (lokalne zaplecze API dla panelu treści Decap CMS), prism (atrapa/mock serwera API z pliku OpenAPI, z walidacją żądań), puppeteer-node (Node ze skonfigurowanym puppeteer-core i Chrome do własnych skryptów automatyzacji przeglądarki). Sięgaj po ten skill, gdy trzeba: zbudować instalowalną, działającą offline aplikację webową od szablonu (pwabuilder); opublikować rozszerzenie Chrome (chrome-webstore-upload, wymaga kluczy API); dać frontendowi CMS-a lokalne zaplecze plikowe (decap-server); podać frontendowi działające API zanim backend istnieje, wg opisu OpenAPI (prism); albo napisać własny skrypt zrzutu ekranu/PDF/scrapowania strony (puppeteer-node). Nie mylić z `backstop`/`reg-cli` (regresja wizualna, skill osobny) ani z `wdio`/`appium` (testy end-to-end, nie automatyzacja jednorazowa)."
---

# narzedzia-web-pomocnicze — pwabuilder, chrome-webstore-upload, decap-server, prism, puppeteer-node

## 1. Do czego to służy i kiedy sięgać

Pięć narzędzi bez wspólnego silnika, połączonych tym, że każde rozwiązuje **jeden, wąski** problem w
codziennej pracy nad stroną/aplikacją webową — zbyt wąski na osobny skill każde z osobna, ale razem
dają solidną paczkę "rzeczy pomocniczych, o których warto wiedzieć":

- **`pwabuilder`** (polecenie `pwa`) — oficjalny generator Microsoftu do **Progresywnych Aplikacji
  Webowych** (PWA): `pwa create` pobiera gotowy szablon (Vite + Lit + router) i instaluje zależności,
  `pwa build` kompiluje **razem z manifestem PWA i Service Workerem** gotowym do działania offline —
  różnica względem zwykłego `vite build` to właśnie te dwa pliki (`manifest.json`, `sw.js`)
  wygenerowane automatycznie.
- **`chrome-webstore-upload`** — wysyła i publikuje paczkę rozszerzenia Chrome do Chrome Web Store
  przez oficjalne API Google, z uwierzytelnieniem OAuth2 (klucze — sekcja 3, program z kluczem API).
- **`decap-server`** — lokalny "git gateway": udostępnia pliki repozytorium gita jako proste API
  REST, którego oczekuje panel administracyjny **Decap CMS** (dawniej Netlify CMS) uruchomiony w
  przeglądarce — bez tego serwera panel CMS nie ma jak zapisać zmian na dysku podczas pracy lokalnej.
- **`prism`** — bierze plik OpenAPI i **staje się** serwerem HTTP zgodnym z tym opisem: zwraca
  przykłady zadeklarowane w specyfikacji (albo generuje je dynamicznie ze schematu),
  **waliduje** przychodzące żądania i odpowiada błędem, jeśli nie pasują do kontraktu. Dwa tryby:
  `mock` (samodzielny serwer atrapowy) i `proxy` (przekazuje do prawdziwego backendu, waliduje po
  drodze).
- **`puppeteer-node`** — zwykły `node` z dołożonym `NODE_PATH` (widzi globalnie zainstalowany
  `puppeteer-core`) i zmienną `PUPPETEER_EXECUTABLE_PATH` wskazującą na Chrome for Testing z serwera —
  do pisania **własnych** skryptów automatyzacji przeglądarki (zrzuty, PDF, scraping, wypełnianie
  formularzy), gdy gotowe narzędzie (`backstop`, `lighthouse`, `pa11y`) nie pokrywa potrzeby.

## 2. Kiedy NIE używać i czym zastąpić

- **Regresja wizualna / porównanie zrzutów** → skill `regresja-wizualna` (`backstop`/`reg-cli`) —
  `puppeteer-node` to surowe API do **napisania** takiego porównania samemu, gdy gotowe narzędzie nie
  wystarcza; nie pisz własnego porównania pikseli, jeśli `backstop` już to robi.
- **Audyt wydajności/SEO/dostępności** → `lighthouse`/`unlighthouse`/`pa11y` (gotowe narzędzia
  zbudowane na tym samym silniku Chrome, z metrykami — nie pisz własnego audytu w `puppeteer-node`).
- **Publikacja aplikacji jako PWA na hosting** (nie budowa) → `pwabuilder` kończy się na `dist/`;
  wdrożenie to już `netlify`/`vercel`/`wrangler` (skill `wdrozenia-jamstack-dns`).
- **Testowanie API względem kontraktu OpenAPI** (nie granie roli tego API) → `prism` w trybie `proxy`
  robi dokładnie to (przepis 11) — ale jeśli cel to pełny zestaw testów kontraktowych z asercjami,
  rozważ dedykowane narzędzie testowe wywołujące `prism proxy` jako pośrednika, nie samo `prism` jako
  framework testowy.
- **CMS z panelem hostowanym w chmurze** (nie lokalna praca) → `decap-server` służy **wyłącznie**
  lokalnemu trybowi pracy z systemem plików; produkcyjny Decap CMS zwykle łączy się z gitem przez
  GitHub/GitLab OAuth, bez tego serwera w ogóle.

## 3. Uruchamianie na serwerze Nexusa

| Polecenie | Ścieżka | Wersja potwierdzona |
|---|---|---|
| `pwabuilder` (`pwa`) | `/danaco-nexus/danaco-programs/bin/pwabuilder` | 0.0.17 |
| `chrome-webstore-upload` | `/danaco-nexus/danaco-programs/bin/chrome-webstore-upload` | 4.0.1 |
| `decap-server` | `/danaco-nexus/danaco-programs/bin/decap-server` | — (nasłuchuje domyślnie na porcie 8081) |
| `prism` | `/danaco-nexus/danaco-programs/bin/prism` | 5.16.0 |
| `puppeteer-node` | `/danaco-nexus/danaco-programs/bin/puppeteer-node` | Node v26.8.2 + Chrome for Testing 153 |

**`pwabuilder create`** pobiera szablon **z sieci** — nie działa w pełni
offline; `pwabuilder build` po zainstalowaniu zależności działa już lokalnie.

**`chrome-webstore-upload`** to **program z kluczem API** (zasada z punktu 10 zlecenia): wymaga
zmiennych środowiskowych `CLIENT_ID`, `CLIENT_SECRET`, `REFRESH_TOKEN`, `PUBLISHER_ID` (ewentualnie z
pliku wskazanego zmienną z sufiksem `_FILE` albo `/etc/danaco/klucze/`, wg konwencji Nexusa) —
**agent nigdy nie wypisuje wartości tych zmiennych**. Bez prawdziwych kluczy przetestowano tylko
zachowanie przy ich braku/niepoprawności (przepisy 3–4); realny upload/publikację oznacz **„nie
wykonano — brak klucza”**.

**`decap-server`** działa lokalnie, bez sieci zewnętrznej — udostępnia katalog **repozytorium gita w
bieżącym katalogu roboczym** (nie cały system plików) jako proste API. Uruchom go w **tle**
(`decap-server &` albo `nohup`), bo zajmuje terminal do zamknięcia.

**`prism`** działa w pełni lokalnie/offline w trybie `mock`; tryb `proxy` łączy się z **realnym**
adresem backendu.

**`puppeteer-node`** — Chrome uruchamia się headless, bez potrzeby `xvfb-run`. **Zawsze uruchamiaj
bez zmiennej `DISPLAY`** dziedziczonej z powłoki współdzielonej z innymi zadaniami na serwerze
(`env -u DISPLAY puppeteer-node skrypt.cjs`) — wspólny ekran X używany przez inne zadania (`xvfb-run`)
bywa zawieszony i może zablokować renderowanie bez czytelnego błędu, mimo że Chrome headless **nie
potrzebuje** żadnego ekranu X do działania.

## 4. Przegląd opcji istotnych w praktyce

### 4.1 pwabuilder (`pwa`)

`pwa create [nazwa] --template default|basic|whisper` — **tylko te trzy** nazwy szablonów są
poprawne (`default` — pełny, `basic` — okrojone zależności, `whisper` — z transformers.js/Whisper i
Fluent UI); każda inna nazwa (np. intuicyjne „vanilla”) kończy się czytelnym błędem z listą
poprawnych opcji. `pwa build` — `tsc && vite build`, wynik w `dist/` razem z `manifest.json`/`sw.js`.
`pwa start` — serwer deweloperski Vite (do pracy interaktywnej, nie do automatyzacji bezokienkowej).

### 4.2 chrome-webstore-upload

`upload`/`publish` (bez podkomendy: oba naraz) — `--source` (zip/crx/katalog, domyślnie `cwd` albo
`webExt.sourceDir` z `package.json` — **wymaga obecności `manifest.json`**, inaczej rzuca
nieprzechwycony wyjątek Node zamiast czytelnego komunikatu CLI); `--extension-id`/`--publisher-id`
(albo zmienne środowiskowe `EXTENSION_ID`/`PUBLISHER_ID`); `--trusted-testers`/`--deploy-percentage`
(publikacja stopniowa/testowa zamiast od razu dla wszystkich).

### 4.3 decap-server

Bez opcji wiersza poleceń w praktyce — konfiguruje się **niejawnie** katalogiem, z którego go
uruchomisz (staje się korzeniem repozytorium udostępnianym przez API) i portem domyślnym `8081`.
Panel Decap CMS (osobna aplikacja frontendowa, poza zakresem tego polecenia) łączy się z nim przez
`local_backend` w swojej konfiguracji `config.yml`.

### 4.4 prism

`mock DOKUMENT` — `-p`/`--port` (domyślnie 4010), `-h`/`--host`, `--cors` (domyślnie włączone),
`-d`/`--dynamic` (generuj przykłady ze schematu zamiast używać statycznych `examples` — **uwaga**:
tablice bez `minItems` w schemacie mogą wylosować się jako puste, przepis 10), `--seed WARTOŚĆ`
(deterministyczne losowanie przy `-d` — ten sam seed = ten sam wynik za każdym razem), `--errors`
(zwracaj błąd, gdy odpowiedź **z** przykładu narusza własny schemat — kontrola spójności samej
specyfikacji), `--ignoreExamples` (traktuj spec jak bez przykładów, generuj zawsze dynamicznie).
`proxy DOKUMENT UPSTREAM` — te same opcje portu/hosta, dodatkowo przekazuje żądania do `UPSTREAM` po
walidacji względem `DOKUMENT`.

### 4.5 puppeteer-node

To zwykły `node` — wszystkie standardowe opcje Node (`-e`, `--experimental-*`, ścieżka do skryptu)
działają normalnie. Jedyna różnica względem gołego `node`: zmienne środowiskowe `NODE_PATH`
(widoczność pakietów globalnych) i `PUPPETEER_EXECUTABLE_PATH` (Chrome for Testing) ustawione przez
wrapper **przed** uruchomieniem `node`. Można je nadpisać, eksportując własne wartości przed
wywołaniem.

## 5. Przepisy krok po kroku (przetestowane 28.09.2026; prism ponownie 02.10.2026)

Wszystko w `~/tmp/skille-proby/narzedzia-web-pomocnicze/`. Specyfikacja OpenAPI w `proby/api.yaml`,
skrypt puppeteer w `proby/zrzut.cjs`, strona testowa w `proby/strona.html`. Pełny log w
`proby/log-przebieg.txt`.

### pwabuilder (2 przepisy)

**1. Błędna nazwa szablonu — czytelny komunikat**
```bash
pwa create moja-pwa --template vanilla
```
Wynik: `Invalid template provided.` + lista trzech poprawnych nazw (`default`, `basic`, `whisper`).
Dobry pierwszy krok, gdy nie pamięta się dokładnych nazw — błąd sam podpowiada poprawne wartości.

**2. Szkielet + budowa**
```bash
pwa create moja-pwa --template basic
cd moja-pwa && pwa build
```
Wynik: `Template fetched`, `Dependencies installed`, potem `tsc && vite build` →
`dist/index.html`, **`dist/manifest.json`**, **`dist/sw.js`** (Service Worker) + zasoby JS/CSS.
Manifest i Service Worker generowane automatycznie z szablonu — to jest właśnie różnica między
zwykłą stroną a PWA (instalowalność, działanie offline).

### chrome-webstore-upload (2 przepisy)

**3. Brak `manifest.json` w katalogu źródłowym**
```bash
chrome-webstore-upload
```
Wynik: nieprzechwycony wyjątek Node (`Error: ... directory does not contain manifest.json`) —
**program kończy się awaryjnie, nie czystym komunikatem CLI**, jeśli katalog źródłowy (domyślnie
`cwd`) nie zawiera poprawnego rozszerzenia. Zawsze sprawdzaj **istnienie** `manifest.json` przed
wywołaniem, zamiast polegać na czytelnym komunikacie błędu.

**4. Błędne/testowe dane uwierzytelniające**
```bash
CLIENT_ID=x CLIENT_SECRET=x REFRESH_TOKEN=x PUBLISHER_ID=x EXTENSION_ID=x \
  chrome-webstore-upload upload --source rozszerzenie.zip
```
Wynik: `❌ The OAuth client was not found.` z odnośnikami do konsoli deweloperskiej i przewodnika
generowania kluczy. **Nie wykonano prawdziwego uploadu — brak klucza.** Wzorzec rozpoznawania w
skrypcie agenta: ta konkretna fraza (`OAuth client was not found`) jednoznacznie wskazuje na
nieprawidłowe/brakujące poświadczenia, różne od błędu sieciowego czy błędu pakietu.

### decap-server (2 przepisy)

**5. Start i zapytanie o metadane repozytorium**
```bash
cd tresc-cms && decap-server &
curl -X POST http://127.0.0.1:8081/api/v1 -H "Content-Type: application/json" \
  -d '{"action":"info","params":{}}'
```
Wynik: `{"repo":"tresc-cms","publish_modes":["simple"],"type":"local_fs"}` — API poprawnie
zidentyfikowało katalog roboczy jako repozytorium gita `tresc-cms` w trybie lokalnego systemu plików.

**6. Ścieżka nieobsługiwana przez API**
```bash
curl http://127.0.0.1:8081/
```
Wynik: `404`. `decap-server` **nie serwuje** żadnej strony HTML pod `/` — to czyste API REST dla
panelu Decap CMS działającego jako osobna aplikacja frontendowa (zwykle otwarta z innego serwera
dev, skonfigurowana żeby łączyć się z tym API jako `local_backend`).

### prism (5 przepisów)

**7. Serwer atrapowy — przykład statyczny**
```bash
prism mock api.yaml -p 4010 &
curl http://127.0.0.1:4010/produkty
```
Wynik: `[{"nazwa":"Kubek Nexus","cena":39.9}]` — dokładnie wartość z pola `examples` w
`proby/api.yaml`. Zero kodu backendu, a frontend dostaje działające API do pracy równoległej z
zespołem backendowym.

**8. Żądanie POST poprawne**
```bash
curl -X POST http://127.0.0.1:4010/zamowienia -H "Content-Type: application/json" -d '{"produkt_id":1}'
```
Wynik: `{"id":42}` (przykład odpowiedzi `201` ze specyfikacji).

**9. Walidacja żądania niezgodnego ze schematem**
```bash
curl -X POST http://127.0.0.1:4010/zamowienia -H "Content-Type: application/json" -d '{}'
```
Wynik: **HTTP 422**, treść w formacie **RFC 7807 Problem Details**:
`"validation":[{"location":["body"],"code":"required","message":"Request body must have required
property 'produkt_id'"}]`. `prism` waliduje żądania względem schematu **automatycznie** — bez
pisania własnej walidacji w backendzie atrapowym.

**10. Tryb dynamiczny z ziarnem — powtarzalność i pułapka pustej tablicy**
```bash
prism mock api.yaml -p 4011 -d --seed nexus-demo
curl http://127.0.0.1:4011/produkty   # wywołanie A
curl http://127.0.0.1:4011/produkty   # wywołanie B
```
Wynik: **oba wywołania zwróciły identycznie `[]`** — `--seed` daje potwierdzoną powtarzalność
(ten sam wynik za każdym razem), ale w tym wypadku wylosowaną wartością jest **pusta tablica**, bo
schemat `type: array` w `proby/api.yaml` nie ma `minItems`. **Pułapka potwierdzona testem**: do
sensownych dynamicznych przykładów tablic zawsze dodaj `minItems: 1` (albo więcej) w schemacie
OpenAPI — inaczej generator losowo (ale powtarzalnie, przy stałym seedzie) zwróci pustą kolekcję.

**11. Tryb proxy z walidacją**
```bash
prism mock api.yaml -p 4012 &
prism proxy api.yaml http://127.0.0.1:4012 -p 4013 &
curl http://127.0.0.1:4013/produkty
```
Wynik: `[{"nazwa":"Kubek Nexus","cena":39.9}]` — żądanie przeszło przez proxy do backendu (tu:
kolejny mock, w realnym użyciu prawdziwy serwer) i wróciło poprawnie, po walidacji względem tej samej
specyfikacji po obu stronach. Dobry sposób wpięcia kontroli kontraktu API **między** frontendem a
prawdziwym backendem bez zmiany kodu żadnego z nich.

**11a. Proxy wykrywa niezgodność prawdziwego API z kontraktem (sprawdzone 02.10.2026)**

Prism 5.16.0. Serwer „produkcyjny” zwraca `{"id": 1, "nazwa": "Kubek", "cena": "39,99"}` (cena jako
tekst), kontrakt wymaga `cena: number`:

```bash
prism proxy api.yaml http://127.0.0.1:17094 -h 127.0.0.1 -p 17092 --errors &
curl -i http://127.0.0.1:17092/produkty
# HTTP/1.1 500 Internal Server Error
# sl-violations: [{"location":["response","body","0","cena"],"severity":"Error","code":"type",
#                  "message":"Response body property 0.cena must be number"}]
```

Bez `--errors` proxy przepuszcza odpowiedź i tylko dodaje nagłówek `sl-violations` (oraz wpis w
logu) — do testów kontraktu w CI używaj `--errors` albo sprawdzaj nagłówek. Ten wzorzec łapie
typowe rozjazdy „backend zmienił format, frontend o tym nie wie”, zanim zrobi to użytkownik.

**11b. Walidacja żądań i tryb dynamiczny — co sprawdzić w kontrakcie (sprawdzone 02.10.2026)**

| Żądanie do `prism mock` | Wynik |
|---|---|
| `GET /produkty` | statyczny `example` ze specyfikacji: `[{"id":1,"nazwa":"Kubek Łódź","cena":39.99}]` |
| `GET /produkty?kategoria=buty` (enum: kubki, koszulki) | **422** |
| `POST` z `nazwa: ""`, `cena: -5` | **422**, `validation`: `body.nazwa … must NOT have fewer than 1 characters` (i cena) |
| poprawny `POST` | 201 `{"id":0,"nazwa":"string","cena":0}` — bez przykładu odpowiedzi prism zwraca wartości zastępcze |
| `GET` z nagłówkiem `Prefer: dynamic=true` | losowe dane **z dodatkowymi polami** (`"cupidatat_3d": false, …`) |

Wnioski dla jakości kontraktu: podawaj `example`/`examples` dla odpowiedzi (inaczej frontend
dostaje `"string"` i `0`), ustaw `additionalProperties: false` w schematach obiektów (inaczej tryb
dynamiczny i walidacja dopuszczają dowolne pola), `minItems` dla tablic, `enum`, `minimum`,
`minLength` — prism waliduje dokładnie tyle, ile zapisano w specyfikacji.

### puppeteer-node (3 przepisy)

**12. Widoczność pakietu globalnego tylko przez wrapper**
```bash
node -e "console.log(require.resolve('puppeteer-core'))"          # zwykly node: BŁĄD
puppeteer-node -e "console.log(require.resolve('puppeteer-core'))" # przez wrapper: DZIAŁA
```
Wynik: gołe `node` nie widzi `puppeteer-core` (`Cannot find module`); `puppeteer-node` (ten sam
`node`, ale z `NODE_PATH` ustawionym przez wrapper na globalne `node_modules`) poprawnie zwraca
ścieżkę do pakietu.

**13. PUŁAPKA POTWIERDZONA: ESM (`import`) ignoruje `NODE_PATH`**
```bash
env -u DISPLAY puppeteer-node zrzut.mjs   # plik z "import puppeteer from 'puppeteer-core'"
```
Wynik: `Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'puppeteer-core'` — mimo że ten sam pakiet
jest widoczny przez `require()` (przepis 12). To **udokumentowane zachowanie samego Node.js**:
zmienna `NODE_PATH` działa wyłącznie dla rozwiązywania modułów CommonJS (`require`), resolwer modułów
ES (`import`, pliki `.mjs`) ją **całkowicie ignoruje**. Nie jest to błąd wrappera `puppeteer-node` —
dotyczy dowolnego `node` na dowolnym serwerze.

**14. Rozwiązanie: skrypt CommonJS (`.cjs`, `require`)**
```bash
env -u DISPLAY puppeteer-node zrzut.cjs
```
(`proby/zrzut.cjs`: `require("puppeteer-core")`, `puppeteer.launch({executablePath:
process.env.PUPPETEER_EXECUTABLE_PATH, args: ["--no-sandbox", "--disable-dev-shm-usage"]})`, otwiera
`proby/strona.html` przez `file://`, czyta tytuł i tekst `#tytul` przez `page.$eval`, zapisuje
`zrzut.png` i `strona.pdf`.) Wynik: `TYTUL_STRONY: Nexus - test`, `TEKST_H1: Witaj w Nexus`,
`zrzut.png` (PNG 800×400 potwierdzone przez `file`), `strona.pdf` (PDF 1.4, 1 strona). **Zawsze pisz
skrypty dla `puppeteer-node` jako `.cjs`/`require()`, nigdy `.mjs`/`import`.**

## 6. Jakość, wydajność, limity, typowe pułapki

- **PUŁAPKA GŁÓWNA (przepis 13)**: `.mjs`/`import` z `puppeteer-node` **zawsze** zawiedzie, niezależnie
  od tego, jak poprawnie ustawiony jest `NODE_PATH` — to fundamentalne ograniczenie Node.js, nie coś
  do naprawienia konfiguracją. Skrypty automatyzacji przeglądarki na tym serwerze piszemy jako
  CommonJS.
- **Pułapka `DISPLAY` dziedziczonego z powłoki** (sekcja 3, zgodnie z przypomnieniem koordynatora
  partii): zawsze `env -u DISPLAY` przed `puppeteer-node` na tym współdzielonym serwerze.
- **Pułapka pustej tablicy w trybie dynamicznym `prism`** (przepis 10): brak `minItems` w schemacie
  OpenAPI może dać puste kolekcje nawet przy w pełni deterministycznym, potwierdzonym `--seed`.
- **Pułapka nieczytelnego błędu `chrome-webstore-upload`** (przepis 3): nieprzechwycony wyjątek Node
  zamiast eleganckiego komunikatu CLI przy braku `manifest.json` — waliduj wejście samodzielnie przed
  wywołaniem, jeśli skrypt agenta ma dawać czytelne komunikaty.
- **Wydajność potwierdzona**: `prism mock`/`decap-server` startują w 2–3 s; zapytania HTTP do obu —
  pojedyncze milisekundy. `pwa create`+`pwa build` na małym szablonie — rzędu 30–60 s łącznie
  (dominuje pobranie i instalacja zależności npm przez sieć, nie sama budowa). `puppeteer-node` ze
  zrzutem + PDF jednej prostej strony — poniżej 2 s.
- **Limit `decap-server`**: udostępnia **wyłącznie** system plików repozytorium, w którym go
  uruchomiono — nie obsługuje trybu `git-gateway` łączącego się z GitHub/GitLab API (to inny tryb
  pracy Decap CMS, poza zakresem tego pojedynczego polecenia).
- **Limit `prism`**: waliduje **strukturę** żądania/odpowiedzi względem schematu, nie logikę
  biznesową — atrapa nie sprawdzi np. czy `produkt_id` faktycznie istnieje w żadnej bazie, bo żadnej
  bazy nie ma. To narzędzie do równoległej pracy nad frontendem, nie substytut prawdziwych testów
  integracyjnych.
- **Jakość na poziomie studia**: PWA budowana `pwabuilder`em dla klienta wymaga **własnych** ikon/
  kolorów w `manifest.json` (domyślny szablon ma generyczne wartości) — zawsze podmień przed oddaniem
  materiału, inaczej ekran instalacji na telefonie klienta pokaże domyślną ikonę PWABuildera, nie
  markę Danaco/klienta.
- **Rozmiar**: `node_modules` po `pwa create` — dziesiątki MB (w testach: 95 MB po `pwa build`
  włącznie z `dist/`) — zawsze usuń przed oddaniem wyniku, zostaw tylko `dist/` (produkcyjny wynik
  budowy) i/albo `src/`+`package.json` (źródła do dalszej pracy), nigdy `node_modules`.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`pwabuilder build` → `lighthouse`**: po zbudowaniu PWA sprawdź wynik audytem Lighthouse (kategoria
  PWA — obecność i poprawność manifestu, rejestracja Service Workera) zamiast ufać samemu faktowi, że
  pliki `manifest.json`/`sw.js` istnieją.
- **`prism mock` → frontend w budowie**: wskaż `baseURL` frontendu na `http://127.0.0.1:4010` zamiast
  prawdziwego backendu, żeby pracować nad interfejsem, zanim backend istnieje — zmiana jednego adresu
  URL, gdy backend będzie gotowy.
- **`decap-server` → panel Decap CMS**: uruchom razem z lokalnym serwerem statycznym serwującym sam
  panel (np. `vite`/`npx serve`), skonfigurowanym w `config.yml` na `local_backend: true` — dwa
  procesy współpracujące, `decap-server` to tylko API danych.
- **`puppeteer-node` → dowolny inny krok potoku**: skrypty `.cjs` z tego skilla to naturalny "klej"
  między etapami — np. zrzut ekranu wygenerowanej strony do przeglądu przed publikacją, bez
  angażowania pełnego `backstop`/`playwright` dla jednorazowego zadania.
- **Weryfikacja wyniku dla agenta**: `pwa build` — sprawdź kod wyjścia **i** obecność
  `dist/manifest.json`/`dist/sw.js` (sam kod wyjścia `0` nie gwarantuje, że to faktycznie PWA, a nie
  zwykła strona); `prism`/`decap-server` — kod HTTP odpowiedzi (`200`/`201`/`404`/`422`) jako
  jednoznaczny sygnał; `puppeteer-node` — `file`/`identify` na wygenerowanym pliku (PNG/PDF) plus
  kod wyjścia procesu, nigdy samo "proces się zakończył" jako dowód poprawności zrzutu.

## 8. Licencja

`pwabuilder` — MIT (Microsoft) — bez ograniczeń. `chrome-webstore-upload` (CLI, pakiet
`chrome-webstore-upload-cli`) — MIT. `decap-server` (część projektu Decap CMS) — MIT. `prism`
(Stoplight) — Apache License 2.0. `puppeteer-core` — Apache License 2.0 (Google). Wszystkie pięć bez
ograniczeń użycia komercyjnego; `chrome-webstore-upload` wymaga własnego konta dewelopera Chrome Web
Store (jednorazowa opłata rejestracyjna Google, niezależna od licencji samego narzędzia CLI).
