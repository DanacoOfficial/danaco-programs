---
name: lighthouse
description: "Lighthouse 13.4.1 na serwerze Danaco: audyt jednej strony w Chrome for Testing bez okna, czyli wydajność (LCP, FCP, TBT, CLS), dostępność, dobre praktyki, SEO i nowa kategoria agentic-browsing; raporty HTML, JSON i CSV, profile mobile i desktop, tryb -G/-A z zapisanych artefaktów, podłączenie do chrome-debug. Zawiera zmierzone wyniki strony złej i poprawionej, odczyt nieudanych audytów z JSON, bramkę progów (kod wyjścia nie zależy od wyniku) i pułapki: usunięte --budget-path, ignorowane nieznane flagi, favicon 404. Cały serwis: unlighthouse; CI: lhci. Sięgaj, gdy pada: audyt strony, Core Web Vitals, wynik Lighthouse, wydajność strony, SEO strony."
---

# Lighthouse 13.4.1 — audyt jednej strony w Chrome bez okna

Lighthouse otwiera stronę w Chrome for Testing, uruchomionym bez okna, i ocenia ją w pięciu kategoriach:

- **wydajność**: FCP, LCP, TBT, CLS, Speed Index;
- **dostępność**: podzbiór reguł axe;
- **dobre praktyki**;
- **SEO**;
- **agentic-browsing** (nowość w 13.x): gotowość strony do obsługi przez agentów AI.

Każda kategoria dostaje wynik 0–1 i listę konkretnych audytów z zaleceniami. Raport powstaje jako HTML,
JSON albo CSV. Rejestr serwera oznacza Lighthouse jako obowiązkowy dla stron WWW.

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`) na dwóch
stronach testowych w `$TMPDIR/rozb/lh`, serwowanych lokalnie przez `python3 -m http.server`:

- `zla.html`: skrypt blokujący w `<head>`, zdjęcie 1920 px bez `alt`, brak `lang`, `charset` i opisu,
  słaby kontrast;
- `dobra.html`: poprawiona wersja z `<picture>`, WebP, wymiarami obrazka i `<main>`.

## Do czego służy i kiedy sięgać

- kontrola jakości pojedynczej strony przed oddaniem klientowi;
- Core Web Vitals i wskazanie, co spowalnia stronę (np. LCP 3,9 s na `zla.html` przez zdjęcie 577 KB);
- szybki przegląd dostępności i SEO razem z wydajnością;
- dowód dla klienta w postaci raportu HTML oraz dane JSON do porównań przed i po zmianach;
- ponowna ocena bez Chrome z zapisanych artefaktów (`-G`/`-A`), np. przy zmianie konfiguracji audytów.

### Czym różni się od podobnych narzędzi na serwerze

| Narzędzie | Kiedy lepsze | Różnica wobec lighthouse |
|---|---|---|
| `unlighthouse`, `unlighthouse-ci` | cały serwis, wiele podstron, raport zbiorczy | uruchamia Lighthouse dla każdej podstrony |
| `lhci` 0.15.1 (skill `lhci`) | progi w CI, porównania między commitami, kilka przebiegów z medianą | **budżety `--budget-path` zniknęły z Lighthouse 13**; progi ustawia się asercjami lhci |
| `pa11y`, `pa11y-ci` | pogłębiony audyt WCAG | Lighthouse ma w dostępności tylko 9–11 audytów z wagą |
| `playwright` | interakcje, logowanie, testy E2E | Lighthouse ocenia stan po załadowaniu (tryb `navigation`) |
| `k6`, `locust` | obciążenie wieloma użytkownikami | Lighthouse mierzy doświadczenie jednego użytkownika |
| `smokehouse` (w pakiecie) | testy regresji wyników LHR z własnymi oczekiwaniami | wymaga `--tests-path`; wyniki pisze na sztywno w `<lighthouse>/.tmp` — pakiet jest tylko do odczytu, więc nakładka `bin/smokehouse` daje `.tmp` warstwę zapisu konta (overlay, `/danaco-nexus/danaco-cache/konta/<konto>/warstwy/lighthouse`; od 02.10.2026) |
| `chrome-debug` (w pakiecie) | jeden Chrome z portem CDP dla kilku narzędzi | Lighthouse podłącza się przez `--port` |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/kod/node/bin/lighthouse` → `../lib/node_modules/lighthouse/cli/index.js`; `lighthouse --version` → `13.4.1` |
| Przeglądarka | `chrome` → `/danaco-nexus/danaco-programs/web/chrome/program/linux-153.0.8010.36/chrome-linux64/chrome` (`Google Chrome for Testing 153.0.8010.36`); inną wskazuje zmienna `CHROME_PATH` |
| Konfiguracje wbudowane | `…/lighthouse/core/config/`: `default-config.js`, `desktop-config.js`, `experimental-config.js`, `agentic-browsing-config.js` i inne |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/testy.json`: `lighthouse`, `smokehouse`; `web.json`: `chrome-debug`; status „dziala”, zweryfikowano 2026-09-29 |
| Materiał dodatkowy | `/danaco-nexus/danaco-programs/katalog/skille/lighthouse/references/metryki-i-budzety.md`: metryki Core Web Vitals. Część o `--budget-path` jest nieaktualna, bo tej opcji nie ma w 13.4.1 |

## Pliki tymczasowe i zasoby

- Profil Chrome powstaje tymczasowo przez chrome-launcher i znika po audycie. Po serii prób w `$TMPDIR`
  nie zostały katalogi `lighthouse.*`. Ustaw `export TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp`.
- **Wynik zależy od `--output-path`**: bez niego raport HTML ląduje w bieżącym katalogu pod nazwą z adresu
  i daty. Przy kilku formatach powstają `nazwa.report.html` i `nazwa.report.json`. Raporty są duże
  (JSON 370–540 KB, HTML 480–650 KB), więc zapisuj je w projekcie (np. `raporty/lighthouse/`) albo
  w `$TMPDIR`.
- `-G` zapisuje artefakty (`artifacts.json`, `devtoolslog.json`, `trace.json`, łącznie 2,0 MB),
  a `--save-assets` ślad i logi obok raportu.
- Pojedynczy audyt zajmuje 350–400 MB RAM (`/usr/bin/time`: 353 792–402 772 kB) i trwa 12–14 s.
  Nie uruchamiaj wielu naraz na współdzielonym serwerze.

## Przegląd opcji

| Opcja | Działanie |
|---|---|
| `--chrome-flags="--headless --no-sandbox"` | **zawsze na serwerze** (brak ekranu, brak uprawnień do piaskownicy Chrome) |
| `--output=json/html/csv` (można kilka razy), `--output-path=PLIK/stdout` | format i miejsce raportu |
| `--preset=desktop/perf/experimental` | gotowe konfiguracje; domyślnie mobilna |
| `--form-factor=mobile/desktop`, `--screenEmulation.*`, `--emulatedUserAgent` | szczegóły emulacji (`--emulated-form-factor` już nie istnieje) |
| `--throttling-method=simulate/devtools/provided`, `--throttling.*` | model spowolnienia sieci i CPU |
| `--only-categories=…`, `--only-audits=…`, `--skip-audits=…` | zakres; kategorie: `performance, accessibility, best-practices, seo, agentic-browsing` |
| `--config-path=plik.js`, `--plugins`, `--cli-flags-path=plik.json` | własna konfiguracja, wtyczki, flagi z pliku |
| `-G[=KAT]`, `-A[=KAT]` | zbieranie artefaktów i audyt z zapisanych artefaktów |
| `--port=N`, `--hostname` | podłączenie do działającego Chrome (np. z `chrome-debug`) |
| `--extra-headers='{"Cookie":"…"}'` albo `=plik.json` | nagłówki, np. sesja |
| `--blocked-url-patterns` | blokowanie żądań (np. skryptów analitycznych) |
| `--disable-storage-reset` | bez czyszczenia pamięci podręcznej przed audytem (pomiar „powrotu” użytkownika) |
| `--max-wait-for-load=ms`, `--ignore-status-code` | limity ładowania; audyt mimo statusu błędu |
| `--locale=pl` | język raportu |
| `--disable-full-page-screenshot`, `--save-assets` | mniejszy albo pełniejszy raport |
| `--list-all-audits`, `--list-locales` | listy |
| `--quiet`, `--verbose` | logowanie; `--view` na serwerze bez ekranu nie działa |

### Kody wyjścia (sprawdzone)

| Sytuacja | Komunikat | Kod |
|---|---|---|
| audyt się odbył, niezależnie od wyników | — | 0 |
| niedostępny adres | `Runtime error encountered: Chrome prevented page load with an interstitial…` | 1 |
| strona zwraca 404 | `…unable to reliably load the page… (Status code: 404)`; JSON i tak zapisany z `runtimeError` | 1 |
| 404 z `--ignore-status-code` | audyt strony błędu z ostrzeżeniem w `runWarnings` | 0 |

Niski wynik nie zmienia kodu wyjścia. Bramkę jakości buduj na JSON (przepis 5) albo w `lhci`.

## Przepisy krok po kroku

Na początku przygotuj środowisko i serwer testowy:

```bash
. /danaco-nexus/danaco-programs/katalog/sciezki.sh && export TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp
python3 -m http.server 18899 --bind 127.0.0.1 &        # w katalogu strony; zatrzymanie: kill PID
```

### 1. Pełny audyt z raportem HTML i JSON

```bash
lighthouse http://127.0.0.1:18899/zla.html --output=json --output=html --output-path=./zla \
  --chrome-flags="--headless --no-sandbox" --quiet
```

| Strona | Wydajność | Dostępność | Dobre praktyki | SEO | Agentic | LCP | Czas | RAM |
|---|---|---|---|---|---|---|---|---|
| `zla.html` | 80 | 56 | 92 | 82 | 100 | 3,9 s | 14,1 s | 403 MB |
| `dobra.html` | 100 | 100 | 92 | 100 | 100 | 1,1 s | 12,1 s | 354 MB |

Powstały `zla.report.json` (371 675 B) i `zla.report.html` (480 737 B). Kod wyjścia 0.

### 2. Które audyty obniżyły wynik

```bash
python3 - <<'EOF'
import json
d = json.load(open("zla.report.json"))
for kat in d["categories"]:
    ids = [r["id"] for r in d["categories"][kat]["auditRefs"] if r.get("weight", 0) > 0]
    zle = [(i, d["audits"][i]["score"]) for i in ids if d["audits"][i]["score"] is not None and d["audits"][i]["score"] < 1]
    print(kat, zle)
EOF
```

Wyniki dla `zla.html`:

- dostępność: `color-contrast`, `html-has-lang`, `image-alt`, `landmark-one-main`;
- dobre praktyki: `charset`, `errors-in-console`;
- SEO: `meta-description`, `image-alt`;
- wydajność: `first-contentful-paint` 0,45, `largest-contentful-paint` 0,52, `speed-index` 0,74.

Na `dobra.html` zostały tylko `image-size-responsive` (obraz 800 px bez `srcset` na ekranie mobilnym)
i `errors-in-console`. Ten drugi to 404 na `/favicon.ico`, bo serwer testowy nie ma favikony
(`items`: `network`, „Failed to load resource: … 404”). Dodaj favikonę, a wynik dobrych praktyk wzrośnie.

### 3. Profil mobilny, desktopowy i bez symulacji

```bash
lighthouse URL --preset=desktop --output=json --output-path=./desktop.json --chrome-flags="--headless --no-sandbox" --quiet
lighthouse URL --throttling-method=provided --output=json --output-path=./bez.json --chrome-flags="--headless --no-sandbox" --quiet
```

| Tryb dla `zla.html` | formFactor | Wydajność | LCP | FCP | Czas |
|---|---|---|---|---|---|
| domyślny | mobile, simulate | 80 | 3,9 s | — | 14,1 s |
| `--preset=desktop` | desktop, simulate | 99 | 0,9 s | 0,8 s | 12,9 s |
| `--throttling-method=provided` | mobile, provided | 100 | 1,2 s | 1,2 s | 21,8 s |

Profil mobilny symuluje wolne łącze i słabszy procesor, więc ta sama strona dostaje 80 zamiast 99.
`provided` mierzy rzeczywiste warunki serwera, czyli localhost bez opóźnień, i daje nierealnie dobre
wyniki. Porównuj tylko wyniki z tym samym profilem, a raport dla klienta podawaj dla telefonu i dla
komputera.

### 4. Powtarzalność pomiaru

```bash
for i in 1 2 3; do lighthouse URL --only-categories=performance --output=json --output-path=./p$i.json \
  --chrome-flags="--headless --no-sandbox" --quiet; done
```

Trzy przebiegi na `zla.html` dały wydajność 82, 82 i 80 oraz LCP 3904, 3905 i 3902 ms. Tryb `simulate`
(model lantern) jest stabilny. Przy `devtools` i `provided` rozrzut zależy od obciążenia serwera.
Do decyzji bierz medianę z 3–5 przebiegów (`lhci collect --numberOfRuns=5`).

### 5. Bramka jakości ze skryptu

```bash
python3 - <<'EOF'
import json, sys
d = json.load(open("zla.report.json"))
progi = {"performance": 0.9, "accessibility": 0.9, "seo": 0.9}
wyniki = {k: d["categories"][k]["score"] for k in progi}
print(wyniki)
sys.exit(0 if all(wyniki[k] >= v for k, v in progi.items()) else 1)
EOF
```

Lighthouse zwraca 0 przy każdym wyniku, więc o sukcesie decyduje skrypt. Tu zwrócił 1 dla `zla.html`
(0,80 / 0,56 / 0,82). W CI z historią wyników użyj `lhci assert`.

### 6. Raport na stdout i wybrane kategorie

```bash
lighthouse URL --only-categories=seo --output=json --output-path=stdout --chrome-flags="--headless --no-sandbox" --quiet \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['categories']['seo']['score'])"     # 0.82
lighthouse URL --output=csv --output-path=./zla.csv --only-categories=accessibility --chrome-flags="--headless --no-sandbox" --quiet
```

Ograniczenie kategorii niewiele skraca czas: sama dostępność trwała 12,6 s, bo dominuje start Chrome
i ładowanie strony. CSV zaczyna się od kolumn `"requestedUrl","finalDisplayedUrl","fetchTime","gatherMode"`.

### 7. Zbieranie raz, audyt wiele razy (`-G` i `-A`)

```bash
lighthouse URL -G=./artefakty --chrome-flags="--headless --no-sandbox" --quiet     # 14,7 s, 2,0 MB
lighthouse -A=./artefakty --output=json --output-path=./z-artefaktow.json --quiet   # 2,5 s, bez Chrome
```

Audyt z artefaktów dał identyczne wyniki (80/56/92/82/100) w 2,5 s. Przydaje się przy strojeniu
konfiguracji, wtyczek i `--only-audits` bez ponownego ładowania strony oraz do archiwizacji
pomiaru jako dowodu.

### 8. Strona zwracająca błąd

```bash
lighthouse http://127.0.0.1:18899/nie-ma.html --output=json --output-path=./404.json --chrome-flags="--headless --no-sandbox" --quiet
lighthouse http://127.0.0.1:18899/nie-ma.html --ignore-status-code --output=json --output-path=./404b.json --chrome-flags="--headless --no-sandbox" --quiet
```

Bez flagi: kod 1 i komunikat „unable to reliably load the page… (Status code: 404)”, ale JSON z polem
`runtimeError` i tak powstał (415 KB). Z `--ignore-status-code`: kod 0 i ocena strony błędu (wydajność 1,
dostępność 0,93) z ostrzeżeniem w `runWarnings`. Przydaje się przy audycie własnej strony 404.

### 9. Strony za logowaniem i bez skryptów zewnętrznych

```bash
lighthouse URL --extra-headers='{"Cookie":"sesja=…"}' --chrome-flags="--headless --no-sandbox" --quiet
lighthouse URL --blocked-url-patterns='*google-analytics*' --blocked-url-patterns='*hotjar*' --chrome-flags="--headless --no-sandbox" --quiet
```

Ciasteczko sesji trzymaj w pliku (`--extra-headers=./naglowki.json`, prawa 0600, poza repozytorium) i
nie wpisuj go w historię poleceń. Blokowanie pokazuje koszt skryptu: po zablokowaniu `*wolny.js`
(skrypt blokujący 600 ms w `<head>` na `zla.html`) FCP spadło z 3,2 s do 0,8 s, a wydajność wzrosła
z 82 do 88. LCP zostało na 3,9 s, bo zależy od zdjęcia.

### 10. Wspólny Chrome dla kilku narzędzi

```bash
chrome-debug --port=9222 --headless=new --no-sandbox &
lighthouse URL --port=9222 --output=json --output-path=./z-portu.json --quiet
```

`chrome-debug` wypisał `✨  Chrome debugging port: 19222`, a `curl http://127.0.0.1:19222/json/version`
zwrócił `"Browser": "Chrome/153.0.8010.36"`. Lighthouse z `--port=19222` wykonał audyt w 11,6 s
(100/100/92/100/100). Rejestr zastrzega, żeby nie wywoływać `chrome-debug` z `--help` ani `--version`,
bo wtedy też startuje przeglądarkę. Tak samo może się podłączyć puppeteer. Po pracy zakończ proces
Chrome (`ps -eo pid,args | grep '[r]emote-debugging-port=9222'` i `kill`).

### 11. Co naprawdę mierzy kategoria agentic-browsing

```bash
python3 -c "import json; d=json.load(open('dobra.report.json'))
for r in d['categories']['agentic-browsing']['auditRefs']: print(r['id'], r.get('weight'), d['audits'][r['id']]['score'])"
```

W 13.4.1 wynik tej kategorii zależy tylko od dwóch audytów z wagą 1:

- `agent-accessibility-tree` („Accessibility tree is well-formed”);
- `cumulative-layout-shift`.

Cztery pozostałe mają wagę 0 i są wyłącznie informacyjne: `llms-txt`, `webmcp-registered-tools`,
`webmcp-form-coverage` i `webmcp-schema-validity`. Dlatego obie strony testowe, także bez `llms.txt`,
dostały 100. Plik `llms.txt` i narzędzia WebMCP warto dodać, ale na wynik nie wpływają.

### 12. Raport po polsku

```bash
lighthouse URL --locale=pl --output=html --output-path=./raport-pl --chrome-flags="--headless --no-sandbox" --quiet
```

Z `--locale=pl` kategoria nazywa się „Ułatwienia dostępu”, a audyt `image-alt` „Elementy graficzne
nie mają atrybutów `[alt]`”. Identyfikatory audytów i kluczy JSON zostają angielskie, więc skrypty
działają bez zmian. Lista języków: `lighthouse --list-locales`.

### 13. Wiele stron z Node.js i jednym Chrome

```javascript
import lighthouse from '/danaco-nexus/danaco-programs/kod/node/lib/node_modules/lighthouse/core/index.js';
import * as chromeLauncher from '/danaco-nexus/danaco-programs/kod/node/lib/node_modules/lighthouse/node_modules/chrome-launcher/dist/index.js';

const adresy = ['http://127.0.0.1:18899/zla.html', 'http://127.0.0.1:18899/dobra.html'];
const chrome = await chromeLauncher.launch({chromeFlags: ['--headless', '--no-sandbox']});
try {
  for (const url of adresy) {
    const wynik = await lighthouse(url, {port: chrome.port, output: 'json', logLevel: 'error',
                                         onlyCategories: ['performance', 'accessibility']});
    const k = wynik.lhr.categories;
    console.log(url, Math.round(k.performance.score * 100), Math.round(k.accessibility.score * 100));
  }
} finally {
  await chrome.kill();
}
```

`node audyt.mjs` wypisał `…/zla.html 81 56` i `…/dobra.html 100 100` w 25,5 s (377 MB). Pakiet jest
modułem ESM w globalnym `node_modules`, więc importuje się go ścieżką bezwzględną. `chrome-launcher`
leży w `lighthouse/node_modules`. Jeden Chrome nie skraca czasu audytów (każdy ładuje stronę od nowa),
ale upraszcza sprzątanie, a obiekt `lhr` jest od razu dostępny w kodzie. Przy wielu podstronach
wygodniejszy jest `unlighthouse`.

## Integracja z innymi programami serwera

- **Budowanie:** audytuj wersję produkcyjną (`vite build` i `vite preview`, `npm run build && npm start`),
  a nie serwer deweloperski z niezminifikowanym kodem.
- **Poprawki wydajności:** obrazy przez `jpegoptim`, `cjpegli`, `cwebp`, `avifenc`, `pngquant` i
  `oxipng` oraz `<picture>` z `srcset`, jak w `dobra.html`: LCP spadł z 3,9 s do 1,1 s.
- **Dostępność:** `pa11y` dla pełnego WCAG, a `vnu`/`html-validate` dla poprawności HTML.
- **Serwis:** `unlighthouse` (wszystkie podstrony), a `lhci` do CI z progami i historią.
- **Raporty:** `jq` i Python na JSON (przepisy 2 i 5), a HTML dla klienta.

## Wydajność

- 12–14 s i 350–400 MB na audyt; tryb `provided` na localhoście trwał 21,8 s.
- Ograniczanie kategorii prawie nie skraca pomiaru (12,6 s dla samej dostępności).
- `-A` z zapisanych artefaktów: 2,5 s bez przeglądarki.
- Audyty uruchamiaj po kolei. Równoległe Chrome'y zaburzają pomiary wydajności i obciążają serwer.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unable to connect to Chrome`, kod 1 | brak `--headless`/`--no-sandbox` | `--chrome-flags="--headless --no-sandbox"` |
| `--budget-path` albo `--emulated-form-factor` bez efektu i bez błędu | opcje usunięte w nowszych wersjach, a nieznane flagi są **po cichu ignorowane** (kod 0) | progi w `lhci`, `--form-factor` albo `--preset=desktop` |
| wydajność 80 na mobile, a 99 na desktopie | inny profil emulacji | porównuj te same profile (przepis 3) |
| `errors-in-console` na prostej stronie | 404 na `favicon.ico` | dodaj favikonę |
| kod 1, „interstitial” | serwer nie działa albo zły port | `curl -sI URL` przed audytem |
| kod 1, „Status code: 404” | brak strony | poprawny adres albo `--ignore-status-code` |
| skrypt CI przechodzi mimo słabego wyniku | kod wyjścia nie zależy od wyniku | próg w skrypcie albo `lhci assert` |
| niepowtarzalne wyniki | `devtools`/`provided` i obciążenie serwera | `simulate`, mediana 3–5 przebiegów |
| brak raportu po `--view` | brak ekranu | otwórz `.html` lokalnie |
| audyt strony za logowaniem pokazuje logowanie | brak sesji | `--extra-headers` z ciasteczkiem albo skrypt przez puppeteer |
| agentic-browsing 100 mimo braku `llms.txt` | `llms-txt` i audyty WebMCP mają wagę 0 | wynik zależy od drzewa dostępności i CLS (przepis 11) |
| raport po polsku psuje skrypt | skrypt szuka przetłumaczonych tytułów | opieraj się na identyfikatorach audytów, nie na `title` (przepis 12) |

## Checklista

- [ ] Audytowana jest wersja produkcyjna pod stałym adresem, a serwer testowy ma favikonę.
- [ ] `--chrome-flags="--headless --no-sandbox"`, raport w projekcie albo `$TMPDIR`.
- [ ] Wyniki dla profilu mobilnego i desktopowego, a przy decyzjach mediana z kilku przebiegów.
- [ ] Nieudane audyty odczytane z JSON (przepis 2) i przełożone na konkretne poprawki.
- [ ] Progi sprawdzane skryptem albo `lhci`, bo sam kod wyjścia niczego nie mówi o wyniku.
- [ ] Procesy testowe (serwer HTTP, `chrome-debug`) zatrzymane po pracy.

## Ścieżka nauki

1. **Podstawy:** pełny audyt, HTML i JSON, odczyt kategorii (przepisy 1–2).
2. **Pomiar:** profile, dławienie, powtarzalność, mediana (przepisy 3–4).
3. **Automatyzacja:** bramka ze skryptu, stdout, CSV, `lhci` (przepisy 5–6).
4. **Zaawansowane:** `-G`/`-A`, strony błędów, nagłówki i blokowanie żądań, wspólny Chrome, własne
   konfiguracje w `core/config/` (przepisy 7–10).
5. **Kontekst i programowanie:** skład kategorii agentic-browsing, raport po polsku, Node API
   (przepisy 11–13).
6. **Szerzej:** `unlighthouse` dla serwisu, `pa11y` dla WCAG, optymalizacja obrazów pod LCP.

## Licencja

Lighthouse jest wydany na licencji **Apache-2.0** (`"license": "Apache-2.0"` w `package.json` pakietu).
Użycie komercyjne jest wolne. Raporty są wynikiem pracy i nie podlegają licencji programu.
