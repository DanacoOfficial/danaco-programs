# BackstopJS i reg-cli – polecenia, konfiguracja, sprawdzone przepisy

Przepisy sprawdzone 28.09.2026 (BackstopJS 6.3.25, reg-cli 0.19.0-rc3); przykłady pakietu – 02.10.2026.
Od 02.10.2026 nakładka `backstop` sama ustawia `PUPPETEER_EXECUTABLE_PATH` (eksport ręczny niepotrzebny,
nie szkodzi). Zawsze `env -u DISPLAY backstop …`, w configu `engineOptions.args: ["--no-sandbox","--disable-dev-shm-usage"]`,
`url` bezwzględny (`file:///…` albo `http://127.0.0.1:PORT/…`).

## 1. Opcje

### 4.1 backstop — polecenia

| Polecenie | Działanie |
|---|---|
| `backstop init` | generuje szablon `backstop.json` + `backstop_data/engine_scripts` w bieżącym katalogu (**nadpisuje** istniejący config) |
| `backstop reference` | tworzy/nadpisuje **wzorzec** (usuwa poprzedni) — używaj przy pierwszym uruchomieniu albo świadomym zresetowaniu bazy porównania |
| `backstop test` | robi nowe zrzuty i porównuje z wzorcem; **kod wyjścia 1**, jeśli jakikolwiek scenariusz przekroczył próg różnicy |
| `backstop approve` | kopiuje ostatnie zrzuty testowe do wzorca (zatwierdza zmianę jako nowy stan referencyjny) |
| `backstop openReport` | otwiera raport HTML w przeglądarce (wymaga środowiska z oknem — w piaskownicy bez sensu, użyj `report: ["CI"]` i czytaj `ci_report/xunit.xml` zamiast tego) |
| `--config=PLIK` | wskazuje config inny niż domyślny `backstop.json` |
| `--filter=REGEX` | ogranicza `test`/`reference`/`approve` do scenariuszy pasujących etykietą |

### 4.2 backstop — kluczowe pola konfiguracji

`misMatchThreshold` (% różnicy dopuszczalny bez zgłoszenia błędu, per scenariusz); `delay` (ms
czekania po załadowaniu strony przed zrzutem — istotne przy animacjach/czcionkach ładowanych
asynchronicznie); `hideSelectors`/`removeSelectors` (ukryj/usuń elementy niedeterministyczne — zegar,
reklamy, awatar losowy — **przed** zrzutem, żeby nie generowały fałszywych różnic); `selectors`
(zamiast całej strony, zrzuty konkretnych elementów CSS — szybsze i bardziej odporne na szum niż cała
strona); `report: ["CI"]` (generuje `backstop_data/ci_report/xunit.xml`, format JUnit gotowy dla
większości systemów CI, bez potrzeby przeglądarki do przeglądu wyniku); `asyncCaptureLimit`/
`asyncCompareLimit` (współbieżność — niżej na współdzielonym serwerze).

### 4.3 backstop — haki `onBeforeScript`/`onReadyScript`

Domyślny config z `backstop init` wskazuje dwa pliki w `backstop_data/engine_scripts/puppet/`:
`onBefore.js` (uruchamiany zaraz po starcie przeglądarki, przed nawigacją — typowe użycie: ustawienie
nagłówków HTTP, ciasteczek logowania, blokowanie zasobów jak reklamy/analytics przez
`page.setRequestInterception`) i `onReady.js` (uruchamiany po załadowaniu strony i upływie `delay`,
przed zrzutem — typowe użycie: `page.evaluate()` wstrzykujące CSS wyłączający migające kursory/
animacje karuzeli, których żaden `delay` nie ustabilizuje). Dla prostych scenariuszy statycznych
(jak karta produktowa z przepisów) oba pliki mogą zostać w wersji domyślnej — ich moc ujawnia się dopiero przy
stronach wymagających logowania albo z elementami z natury niedeterministycznymi wizualnie.

### 4.4 reg-cli — opcje

`reg-cli AKTUALNY OCZEKIWANY DIFF` (trzy argumenty pozycyjne, w tej kolejności — pomylenie
aktualny/oczekiwany nie zmienia wyniku diff, ale zmienia znaczenie `-U`, które nadpisuje
**oczekiwany**). `-T`/`--thresholdRate` (udział pikseli, które mogą się różnić, 0–1 — przepis 9);
`-S`/`--thresholdPixel` (bezwzględna liczba pikseli zamiast udziału — lepsze dla obrazów o bardzo
różnych rozmiarach w jednym zestawie); `-M`/`--matchingThreshold` (czułość algorytmu YIQ per piksel,
0 = najbardziej czuły); `-U`/`--update` (kopiuje aktualne → oczekiwane dla **wszystkich** różniących
się plików — zatwierdzenie zbiorcze, przepis 11); `-R`/`--report` (samodzielny plik HTML z osadzonymi
podglądami — jeden plik do wysłania e-mailem/wklejenia do zgłoszenia); `-J`/`--json` (domyślnie
`./reg.json` — do programowego przetwarzania wyniku przez agenta); `--junit` (raport w formacie JUnit
XML, jak `backstop`); `-I`/`--ignoreChange` (zawsze kod wyjścia 0, nawet przy różnicach — do trybu
"tylko wygeneruj raport, nie failuj builda"); `-C`/`--concurrency` (domyślnie 4 procesy równoległe).

## 2. Przepisy

Strona testowa: karta produktowa (tło `#1a2b6d`), config jak w `examples/01-backstop-strona/backstop.json`.

### BackstopJS (6 przepisów)

**1. Szablon konfiguracji**
```bash
backstop init
```
Wynik: `backstop.json` (domyślny scenariusz wskazujący na `https://garris.github.io/BackstopJS/`,
viewporty `phone`/`tablet`) + katalog `backstop_data/engine_scripts`. Zawsze **nadpisz** własnym
scenariuszem (własny `url` typu `file://…`) — domyślny wzorzec testuje **cudzą** stronę demo.

**2. Utworzenie wzorca**
```bash
export PUPPETEER_EXECUTABLE_PATH=/danaco-nexus/danaco-programs/bin/chrome
backstop reference --config=backstop.json
```
Wynik: `CREATING NEW REFERENCE FILE`, `successfully executed in [0.548s]`, plik
`backstop_data/bitmaps_reference/nexus_demo_karta_produktowa_0_document_0_desktop.png`.

**3. Wykrycie zmiany (test po modyfikacji CSS)**
```bash
sed -i 's/#1a2b6d/#8b1a2b/' strony/karta.html   # niebieski -> bordowy
backstop test --config=backstop.json
```
Wynik: `compare | ERROR { content: 8.14%, threshold: 0.1% }`, `0 Passed / 1 Failed`, `*** Mismatch
errors found ***`. **Prawdziwy kod wyjścia procesu: `1`** (zweryfikowane BEZ przepuszczania przez
`tail` — patrz pułapka w sekcji 6: `$?` po `polecenie | tail` czyta kod wyjścia `tail`, nie
`backstop`). Zapisany też `failed_diff_*.png` — wizualizacja różnicy obok samego zrzutu.

**4. Zatwierdzenie nowej wersji jako wzorca**
```bash
backstop approve --config=backstop.json
```
Wynik: `Copying from backstop_data/bitmaps_test to backstop_data/bitmaps_reference`, plik promowany.
Od tej pory bordowa wersja jest oficjalnym wzorcem.

**5. Potwierdzenie zgodności po zatwierdzeniu**
```bash
backstop test --config=backstop.json    # bez żadnej zmiany w stronie
```
Wynik: `compare | OK`, `1 Passed / 0 Failed`, kod wyjścia `0` — potwierdza, że `approve` faktycznie
zaktualizował wzorzec, nie tylko wyciszył błąd.

**6. Wiele viewportów w jednym scenariuszu**
```json
"viewports": [
  { "label": "telefon", "width": 375, "height": 667 },
  { "label": "desktop", "width": 1000, "height": 600 }
]
```
```bash
backstop reference --config=backstop.json
```
Wynik: dwa pliki, `..._0_document_0_telefon.png` i `..._0_document_1_desktop.png` — nazwa koduje
etykietę scenariusza, numer scenariusza, selektor/"document", numer i etykietę viewportu; wygodne do
skryptowego mapowania plik → viewport bez parsowania JSON raportu.

### reg-cli (6 przepisów)

**7. Kontrolne porównanie identycznych obrazów**
```bash
cp oczekiwane/karta.png aktualne/karta.png
reg-cli aktualne oczekiwane diff -J wynik.json
```
Wynik: `✔ pass aktualne/karta.png`, `✔ 1 file(s) passed.`, kod wyjścia `0`.

**8. Wykrycie prawdziwej różnicy + obraz różnicy**
```bash
reg-cli aktualne oczekiwane diff -R raport.html -J wynik.json
```
(`aktualne/karta.png` = zrzut PO zmianie koloru). Wynik: `✘ change aktualne/karta.png`, kod wyjścia
`1`, `wynik.json` z `"failedItems":["karta.png"]`, `"diffItems":["karta.png"]`, plik `diff/karta.png`
(22 KB) z wizualizacją różnicy, `raport.html` samodzielny 344 KB (obrazy
osadzone) — jeden plik do wysłania bez potrzeby utrzymywania serwera do podglądu.

**9. Ten sam obraz, wysoki próg tolerancji — przechodzi**
```bash
reg-cli aktualne oczekiwane diff --junit junit.xml -T 0.5 -J wynik-prog.json
```
Wynik: `✔ pass`, kod wyjścia `0` — **ta sama** para obrazów co w przepisie 8, ale `-T 0.5` (toleruj
do 50% zmienionych pikseli) zmienia werdykt. Pokazuje, że wynik reg-cli zawsze trzeba czytać razem z
progiem, jakim go policzono — sam "pass/fail" bez progu w raporcie jest niewystarczający do audytu.

**10. Raport JUnit**
Plik `junit.xml` z przepisu 9:
```xml
<?xml version="1.0"?>
<testsuites name="reg-cli tests" tests="1" failures="0">
  <testsuite name="reg-cli"><testcase name="karta.png"/></testsuite>
</testsuites>
```
Format zgodny z tym samym standardem co `backstop`/`pitest`/`infection` (patrz inne skille tej
partii) — jeden parser JUnit w CI obsłuży raporty ze wszystkich czterech narzędzi jakości naraz.

**11. Zbiorcze zatwierdzenie nowej wersji jako oczekiwanej**
```bash
reg-cli aktualne oczekiwane diff -U
```
Wynik: `✘ change` (raportuje różnicę jak zwykle), `✨ your expected images are updated ✨`, kod
wyjścia `0` (samo `-U` nie failuje builda — aktualizacja się liczy jako sukces). Potwierdzone
`cmp oczekiwane/karta.png aktualne/karta.png` — pliki identyczne po operacji.

**12. Kolejność argumentów ma znaczenie**
`reg-cli AKTUALNY OCZEKIWANY DIFF` — jeśli odwrócisz pierwsze dwa argumenty, `diff`/raport nadal
pokaże tę samą parę różniących się plików (porównanie jest symetryczne), ale `-U` nadpisze **drugi**
podany katalog, czyli przy odwróconej kolejności skasujesz swój prawdziwy wzorzec zamiast go
zaktualizować. Zawsze trzymaj stałą konwencję nazw katalogów (`aktualne`/`oczekiwane`, nie
`a`/`b`) w skryptach agenta, żeby ta kolejność nigdy nie była przypadkowa.


## 3. Łączenie z innymi narzędziami (sprawdzone wzorce)

- **`backstop` → `reg-cli`**: gdy trzeba porównać zrzuty z **dwóch różnych** przebiegów `backstop`
  (np. produkcja vs. staging, każdy ze swoim własnym `bitmaps_reference`) zamiast wzorca z tego
  samego projektu, wskaż `reg-cli` bezpośrednio na oba katalogi `bitmaps_reference` — omija to
  ograniczenie backstopa do jednego wzorca na config.
- **`danaco-web-katalog`/szablony stron → backstop**: przy pracy nad szablonem z kolekcji Danaco,
  `file://` na wyeksportowaną stronę statyczną pozwala złapać regresję wizualną **przed** wdrożeniem
  u klienta, bez potrzeby stawiania serwera testowego.
- **`playwright`/`puppeteer-node` → `reg-cli`**: zrzuty zrobione własnym skryptem Playwright/Puppeteer
  (np. z logowaniem, konkretnym stanem aplikacji trudnym do opisania samym URL-em w configu backstopa)
  trafiają do katalogu `aktualne/`, a `reg-cli` robi resztę — dobry wzorzec, gdy scenariusz jest zbyt
  złożony na deklaratywny config BackstopJS.
- **Weryfikacja wyniku dla agenta**: `backstop test`/`reg-cli` bez `-I` — kod wyjścia procesu (nie
  po potoku!) `0`/`1` jako bramka automatyczna; `ci_report/xunit.xml` (backstop) i `--junit`
  (reg-cli) jako wspólny format JUnit do jednego parsera w raporcie zbiorczym; `wynik.json`
  (`reg-cli -J`) pola `failedItems`/`newItems`/`deletedItems` do rozróżnienia "zmieniony obraz" od
  "brakuje pliku" od "nowy plik bez odpowiednika" — trzy różne sytuacje wymagające różnej reakcji.

