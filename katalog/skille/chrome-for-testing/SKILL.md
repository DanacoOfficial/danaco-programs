---
name: chrome-for-testing
description: "Google Chrome for Testing 153 w trybie bezgłowym (`chrome --headless=new`) — zrzuty ekranu i eksport do PDF gotowych stron HTML, wyciąganie wyrenderowanego DOM po wykonaniu JavaScriptu, oraz serwer protokołu CDP (`--remote-debugging-port`) do sterowania przeglądarką z zewnątrz. Sięgaj po ten skill, gdy trzeba szybko zrobić zrzut ekranu strony/materiału HTML, wygenerować PDF z HTML z wiersza poleceń (bez `weasyprint`, np. gdy strona ma JS, który musi się wykonać przed wydrukiem), albo sprawdzić wyrenderowany wynik strony wygenerowanej przez skrypty materiałów marki Danaco. Do automatyzacji interakcji z przeglądarką (klikanie, wypełnianie formularzy, testy end-to-end, Lighthouse) użyj zamiast tego **`playwright`** — ma własny, zarządzany Chromium i wyższopoziomowe API; ten skill dotyczy WYŁĄCZNIE bezpośredniego, jednorazowego wywołania samego binarium Chrome z flagami wiersza poleceń."
---

# chrome-for-testing — Chrome bezgłowy z wiersza poleceń

## 1. Do czego służy, mocne strony, kiedy NIE używać

Chrome for Testing to oficjalna, stabilna, przeznaczona do automatyzacji dystrybucja przeglądarki Chrome
(bez auto-aktualizacji, bez integracji z kontem Google, wersjonowana precyzyjnie) — dokładnie ta sama
przeglądarka co zwykły Chrome, ale zamrożona na konkretną wersję i pozbawiona elementów niepożądanych
w środowisku serwerowym/CI. Wersja na serwerze: **153.0.8010.36** (`chrome --version`). Na Danaco to
JEDYNE polecenie `chrome` (wywołanie `/danaco-nexus/danaco-programs/bin/chrome` uruchamia dokładnie to binarium).

**Mocne strony:**
- **Tryb `--headless=new`** — renderuje stronę bez żadnego okna/serwera X, prostsze niż `xvfb-run`
  wymagane przez aplikacje Electron (draw.io, Electron) — Chrome for Testing w tym trybie NIE potrzebuje
  wirtualnego bufora ramki (sprawdzone w próbach: zrzut ekranu i PDF zadziałały bez `xvfb-run`).
- **Zrzut ekranu jednym poleceniem** (`--screenshot=plik.png`) — szybki podgląd, jak strona/materiał
  HTML wygląda faktycznie wyrenderowany (czcionki, CSS, JS), nie tylko po analizie samego kodu źródłowego.
- **PDF z pełnym silnikiem renderowania** (`--print-to-pdf`) — w odróżnieniu od `weasyprint`
  (renderuje CSS, ale NIE wykonuje JavaScriptu), Chrome wykonuje JS przed wydrukiem — właściwe narzędzie,
  gdy strona ma dynamiczną treść zależną od skryptu (wykresy renderowane JS, dane wstrzykiwane przez fetch).
- **`--dump-dom`** — wypisuje wyrenderowany DOM (po wykonaniu JS) na stdout, do sprawdzenia programowo
  (np. czy skrypt materiałów marki wstawił oczekiwaną treść), bez wizualnego zrzutu.
- **`--remote-debugging-port`** — otwiera protokół CDP (Chrome DevTools Protocol) na porcie TCP,
  pozwalający sterować przeglądarką z zewnętrznego skryptu/narzędzia (podstawa działania Lighthouse,
  Playwright łączącego się z istniejącą instancją, ręcznej automatyzacji przez WebSocket).
- **`--virtual-time-budget`** — symuluje upływ czasu przeglądarki (timery JS), żeby poczekać na
  opóźnioną zawartość (np. `setTimeout`) bez realnego czekania w czasie rzeczywistym.

**Kiedy NIE używać / czym zastąpić:**
- **Do interakcji z użytkownikiem/formularzami/klikania/testów E2E** — surowe flagi Chrome nie mają API
  do symulowania kliknięć/wypełniania pól; użyj **`playwright`** (osobny skill), które daje wysokopoziomowe
  API nad tym samym silnikiem Chromium.
- **Do audytu wydajności/dostępności/SEO strony** — od tego jest **`lighthouse`**/**`pa11y`** (osobne
  narzędzia, które same uruchamiają i sterują przeglądarką) — nie odtwarzaj ich logiki ręcznymi flagami
  Chrome.
- **Do prostego HTML→PDF bez JS** (dokumenty, faktury, księgi znaku bez dynamicznej treści) — **`weasyprint`**
  jest lżejszy, szybszy do uruchomienia i dedykowany do druku (obsługa `@page`, marginesów, numeracji stron
  w CSS Paged Media) — Chrome for Testing ma sens tylko wtedy, gdy JS faktycznie wpływa na treść przed
  wydrukiem.
- **Jako serwer długo działający bez potrzeby** — każde uruchomienie z `--remote-debugging-port` zostawia
  proces nasłuchujący na porcie; zawsze zamykaj proces po zakończeniu zadania (patrz sekcja 5, pułapki).

## 2. Uruchamianie na serwerze Nexusa

```
/danaco-nexus/danaco-programs/bin/chrome --version
# Google Chrome for Testing 153.0.8010.36
```
Polecenie jest w PATH jako `chrome`. Rzeczywiste binarium leży pod
`/danaco-nexus/danaco-programs/web/chrome/program/linux-153.0.8010.36/chrome-linux64/chrome` — wywołanie `chrome` z PATH
jest cienką nakładką wskazującą na tę ścieżkę; w skryptach i przepisach zawsze używaj samej nazwy
`chrome`, nie pełnej ścieżki wersji (numer wersji w ścieżce zmieni się przy aktualizacji dystrybucji;
polecenie `chrome` z PATH pozostaje stabilnym punktem wejścia niezależnie od wersji).

**Obowiązkowe flagi na tym serwerze (bez interfejsu graficznego, bez uprawnień roota do piaskownicy):**
```bash
chrome --headless=new --no-sandbox --disable-gpu [inne flagi] "file:///sciezka/do/pliku.html"
```
- `--headless=new` — nowszy, dokładniejszy tryb bezgłowy (renderuje identycznie jak tryb z oknem,
  w odróżnieniu od starszego `--headless` bez `=new`, który miał drobne różnice renderowania).
- `--no-sandbox` — piaskownica procesów Chromium wymaga uprawnień niedostępnych procesowi roboczemu na
  tym serwerze; bez tej flagi proces kończy się błędem inicjalizacji.
- `--disable-gpu` — brak akceleracji sprzętowej na serwerze bez GPU do renderowania grafiki — bez tej
  flagi Chrome próbuje zainicjować GPU i może działać wolniej/niestabilnie.

**Praca bez okna, tylko CPU, piaskownica:** sieć wychodząca (np. `file://` lokalny plik nie wymaga sieci,
ale realny URL `http(s)://` idzie przez pośrednika piaskownicy). Komunikaty `ERROR:dbus/object_proxy.cc`
o `UPower`/`NetworkManager` w każdej próbie są **nieszkodliwe** — to standardowe ostrzeżenia braku usług
systemowych desktopowych na serwerze bez środowiska graficznego, nie świadczą o niepowodzeniu zadania.

## 3. Przegląd flag istotnych w praktyce

| Flaga | Działanie |
|---|---|
| `--headless=new` | Tryb bezgłowy (bez okna), dokładny render jak w trybie z GUI. |
| `--no-sandbox` | Wyłącza piaskownicę procesów — wymagane bez uprawnień roota. |
| `--disable-gpu` | Wyłącza akcelerację GPU — wymagane na serwerze bez karty graficznej do renderowania. |
| `--screenshot=PLIK.png` | Zrzut ekranu widocznego obszaru (viewport) po wyrenderowaniu i wykonaniu JS. |
| `--window-size=SZER,WYS` | Rozmiar viewportu w pikselach dla zrzutu ekranu (domyślnie 800×600 — zawsze podawaj jawnie dla materiałów o określonym formacie). |
| `--print-to-pdf=PLIK.pdf` | Renderuje stronę do PDF (silnik druku Chrome, respektuje CSS `@media print`). |
| `--no-pdf-header-footer` | Wyłącza domyślny nagłówek/stopkę PDF (data, URL, numer strony) — prawie zawsze pożądane dla materiałów marki. |
| `--print-to-pdf-no-margins` | Usuwa domyślne marginesy strony PDF — do materiałów zaprojektowanych z własnym marginesem w CSS. |
| `--dump-dom` | Wypisuje na stdout wyrenderowany HTML (po wykonaniu JS) zamiast tworzyć plik. |
| `--virtual-time-budget=MS` | Symuluje upływ czasu (timery JS) przed zrzutem/PDF/dump-dom — czeka na treść ładowaną z opóźnieniem bez realnego oczekiwania. |
| `--remote-debugging-port=PORT` + `--remote-debugging-address=127.0.0.1` | Otwiera CDP na podanym porcie TCP, tylko na localhost — do sterowania z zewnętrznego narzędzia/skryptu. |
| `--user-data-dir=KATALOG` | Osobny profil/katalog danych przeglądarki — **zawsze podawaj własny, tymczasowy katalog** przy wielu równoległych/kolejnych uruchomieniach, żeby uniknąć konfliktu blokady profilu. |
| `--disable-dev-shm-usage` | Używa katalogu tymczasowego zamiast `/dev/shm` na pamięć współdzieloną — zapobiega awarii przy małym `/dev/shm` (typowe w kontenerach; warto dodawać profilaktycznie). |
| `--force-color-profile=srgb` | Wymusza spójny profil koloru sRGB w zrzutach — zapobiega drobnym różnicom kolorystycznym między uruchomieniami na różnych maszynach. |

## 4. Przepisy krok po kroku (mała strona próbna)

Przepisy pochodzą z prób 28.09.2026; 01.10.2026 ponownie sprawdzono zrzut, PDF, `--dump-dom` i czekanie na JavaScript (sekcja 4a).

Przepisy z linią „Wynik próby" zostały faktycznie uruchomione na tym serwerze w tej sesji; pozostałe
(7–12) to udokumentowane wzorce poleceń, nieprzetestowane osobnym uruchomieniem — rozróżniaj je po
obecności tej linii.

### Przepis 1 — zrzut ekranu gotowej strony HTML

```bash
chrome --headless=new --no-sandbox --disable-gpu \
  --screenshot=zrzut.png --window-size=800,600 \
  "file://$(pwd)/strona.html"
```
Wynik próby: `15073 bytes written to file zrzut.png`, czas `0,520 s`. Strona testowa (ciemne tło, tekst
z polskimi znakami `ąćęłńóśźż`) wyrenderowana poprawnie — polskie znaki i kolory CSS oddane wiernie.

### Przepis 2 — PDF z gotowej strony HTML (respektuje JS i CSS druku)

```bash
chrome --headless=new --no-sandbox --disable-gpu \
  --print-to-pdf=strona.pdf --no-pdf-header-footer \
  "file://$(pwd)/strona.html"
```
Wynik próby: `14554 bytes written to file strona.pdf`, czas `0,520 s`. Bez `--no-pdf-header-footer`
Chrome domyślnie dodaje własny nagłówek/stopkę z datą i URL — prawie zawsze niepożądane dla materiałów
marki, zawsze wyłączaj tę flagą.

### Przepis 3 — PDF poziomy, bez marginesów (materiał zaprojektowany z własnym układem)

```bash
chrome --headless=new --no-sandbox --disable-gpu \
  --print-to-pdf=strona-poziomo.pdf --no-pdf-header-footer --print-to-pdf-no-margins \
  "file://$(pwd)/strona.html"
```
Wzorzec do materiałów z własnym układem strony w CSS (np. wizytówki, ulotki), gdzie domyślne marginesy
druku Chrome zepsułyby zaprojektowany layout.

### Przepis 4 — wyciągnięcie wyrenderowanego DOM po wykonaniu JavaScriptu

```bash
chrome --headless=new --no-sandbox --disable-gpu --dump-dom "file://$(pwd)/strona.html"
```
Wynik próby: pełny HTML strony na stdout, z faktyczną wyrenderowaną strukturą (nie surowym plikiem
źródłowym) — różnica widoczna dopiero, gdy strona ma JS modyfikujący DOM po załadowaniu (przepis 6).
Wzorzec do programowej weryfikacji, że skrypt generujący materiał (np. skrypty materiałów marki logo/
ikony/plansze) faktycznie wstawił oczekiwaną treść do strony przed jej wyeksportowaniem.

### Przepis 5 — poczekać na opóźnioną treść JS przed zrzutem (`setTimeout`, animacje startowe)

```bash
chrome --headless=new --no-sandbox --disable-gpu \
  --virtual-time-budget=1000 --dump-dom \
  "file://$(pwd)/js.html"
```
Strona testowa z `setTimeout(() => { ... }, 300)` zmieniającym treść `<div>` po 300 ms. Wynik próby:
`<div id="w">gotowe</div>` — Chrome poczekał (symulowanym, nie realnym czasem) na wykonanie timera przed
zrzutem DOM. Bez `--virtual-time-budget` (albo z budżetem mniejszym niż opóźnienie w JS) zrzut złapałby
stan `<div id="w">ładowanie...</div>` — zawsze dobieraj budżet czasu WIĘKSZY niż najdłuższe opóźnienie
w skrypcie strony, z zapasem.

### Przepis 6 — serwer CDP do sterowania z zewnętrznego narzędzia

```bash
chrome --headless=new --no-sandbox --disable-gpu \
  --remote-debugging-port=19222 --remote-debugging-address=127.0.0.1 \
  --user-data-dir="$(mktemp -d)" about:blank &
sleep 1
curl -s http://127.0.0.1:19222/json/version
kill %1
```
Wynik próby: `DevTools listening on ws://127.0.0.1:19222/devtools/browser/...` w logu startu, potwierdzone
odpytaniem `http://127.0.0.1:19222/json/version` (JSON z wersją Chrome/Protocol/User-Agent). Ten port
CDP to punkt wejścia, którego używają narzędzia typu Lighthouse/Playwright do sterowania istniejącą
instancją przeglądarki zamiast uruchamiania własnej — **zawsze `127.0.0.1`, nigdy `0.0.0.0`** na
współdzielonym serwerze produkcyjnym (otwarty CDP na adresie publicznym pozwala każdemu w sieci
przejąć pełną kontrolę nad przeglądarką, w tym odczyt plików lokalnych przez `file://`).

### Przepis 7 — kontrola koloru spójna między uruchomieniami

```bash
chrome --headless=new --no-sandbox --disable-gpu --force-color-profile=srgb \
  --screenshot=zrzut-srgb.png --window-size=1200,800 \
  "file://$(pwd)/strona.html"
```
Wymuszenie profilu sRGB zapobiega drobnym, trudnym do zdiagnozowania różnicom kolorystycznym między
zrzutami wykonanymi na różnym sprzęcie/w różnych uruchomieniach — istotne przy materiałach marki, gdzie
dokładność koloru (np. akcent Iris) ma znaczenie.

### Przepis 8 — izolowany profil przy wielu kolejnych/równoległych uruchomieniach

```bash
chrome --headless=new --no-sandbox --disable-gpu \
  --user-data-dir="$(mktemp -d)" \
  --screenshot=zrzut2.png "file://$(pwd)/strona.html"
```
Bez jawnego `--user-data-dir` kolejne uruchomienia mogą próbować użyć tego samego domyślnego katalogu
profilu, co przy uruchomieniach równoległych (np. z kilku zadań agenta naraz) kończy się błędem blokady
profilu. `$(mktemp -d)` daje świeży, jednorazowy katalog przy każdym wywołaniu — usuń go po zadaniu.

### Przepis 9 — sprawdzenie strony wygenerowanej przez skrypty materiałów marki (łańcuch)

```bash
python3 tworczy/generuj_plansze.py --wyjscie plansza.html    # skrypt generujący HTML materiału marki
chrome --headless=new --no-sandbox --disable-gpu \
  --screenshot=plansza-podglad.png --window-size=1920,1080 --force-color-profile=srgb \
  "file://$(pwd)/plansza.html"
magick identify plansza-podglad.png    # potwierdzenie wymiarów przed dalszą obróbką
```
Wzorzec pełnego łańcucha weryfikacji: skrypt generuje materiał jako HTML/CSS → Chrome renderuje go
identycznie jak zobaczyłby klient w przeglądarce → zrzut trafia do kontroli jakości (zgodnie z zasadą
Nexusa: plansze czytelne w 100% i 2×) przed publikacją.

### Przepis 10 — porównanie zrzutu z oczekiwanym wzorcem (regresja wizualna, prosty wariant)

```bash
chrome --headless=new --no-sandbox --disable-gpu --screenshot=aktualny.png --window-size=800,600 "file://$(pwd)/strona.html"
magick compare -metric AE wzorzec.png aktualny.png roznica.png 2>&1
```
Prosty wzorzec regresji wizualnej bez dedykowanego narzędzia — `magick compare` (ImageMagick) zwraca
liczbę różniących się pikseli (AE = Absolute Error) i zapisuje wizualizację różnicy; przydatne do
sprawdzenia, czy zmiana w szablonie strony/CSS nie zepsuła wyglądu w sposób niezamierzony.

### Przepis 11 — eksport do PDF w konkretnym formacie papieru

```bash
chrome --headless=new --no-sandbox --disable-gpu \
  --print-to-pdf=a4.pdf --no-pdf-header-footer \
  "file://$(pwd)/strona.html"
```
Rozmiar strony PDF wynika domyślnie z CSS strony (`@page { size: A4; }`) — jeśli strona źródłowa nie
definiuje `@page`, Chrome stosuje domyślny rozmiar (zwykle Letter, nie A4) — dla materiałów w standardzie
polskim/europejskim ZAWSZE ustaw `@page { size: A4; margin: 0; }` w CSS strony źródłowej PRZED
eksportem, nie polegaj na domyślnym rozmiarze Chrome.

### Przepis 12 — zatrzymanie i sprzątanie po uruchomieniu z długo działającym procesem

```bash
PID=$(pgrep -f "remote-debugging-port=19222")
kill "$PID" 2>/dev/null
/bin/rm -rf "$KATALOG_USER_DATA_DIR"
```
Każde uruchomienie z `--remote-debugging-port` (przepis 6) zostawia proces nasłuchujący do momentu
ręcznego zatrzymania — zawsze `kill` po zakończeniu zadania i sprzątnięcie tymczasowego
`--user-data-dir` (potrafi zostawić kilkadziesiąt MB plików profilu w `.tmp/`).

## 4a. Kryteria jakości wyniku i pułapki sprawdzone 01.10.2026 (Chrome 153)

Strona próbna: polski nagłówek, `@page{size:A4;margin:15mm}`, akapit zmieniany przez JavaScript po
1,5 s.

| Sprawdzenie | Wynik | Wniosek |
|---|---|---|
| `--screenshot --window-size=1200,800` | PNG 1200×800, 1,1 s | rozmiar zrzutu = okno; całą długość strony daje CDP/Playwright, nie flaga |
| `--print-to-pdf` bez dodatkowych flag | A4, 1 strona, **w stopce data `1.10.2026, 23:53` i ścieżka `file:///danaco-nexus/danaco-cache/…/s.html`** | domyślna stopka ujawnia ścieżkę lokalną — dla klienta zawsze `--no-pdf-header-footer` |
| PDF i `--dump-dom` bez czekania | akapit `przed` | Chrome drukuje zaraz po `load`; treść z `setTimeout`/`fetch` nie zdąży |
| to samo z `--virtual-time-budget=3000` | akapit `po JS` | czas wirtualny przyspiesza timery — strona „odczekuje” 3 s natychmiast |
| `pdffonts` | `Arimo`, `Arimo-Bold`, osadzone (`emb yes`), polskie znaki poprawne w `pdftotext` | `sans-serif` w Chrome trafił na Arimo, choć `fc-match sans-serif` zwraca Noto Sans — podawaj krój jawnie (`font-family: "Noto Sans"`) albo osadzaj `@font-face` |

Lista kontrolna PDF/zrzutu przed oddaniem: rozmiar strony (`pdfinfo` → `Page size … (A4)`), liczba
stron zgodna z oczekiwaną, brak stopki z adresem, czcionki osadzone (`pdffonts`, kolumna `emb`),
tekst wyszukiwalny (`pdftotext` zwraca treść, a nie pusty wynik), treść JS obecna
(`--virtual-time-budget` albo zrzut przez CDP po warunku), zrzut obejrzany (podgląd PNG).

## 5. Jakość, wydajność, limity i pułapki

- **Wydajność (z prób):** start + render + zapis pliku dla prostej strony statycznej ~0,5 s; ten sam
  rząd wielkości dla zrzutu i PDF. Strony z ciężkim JS/dużą liczbą zasobów będą wolniejsze proporcjonalnie
  do złożoności renderowania, nie do rozmiaru samego binarium Chrome.
- **Pułapka — domyślny rozmiar viewportu 800×600** bez `--window-size` — zawsze podawaj jawnie rozmiar
  dopasowany do docelowego materiału (np. `1920,1080` dla plansz pełnoekranowych, `1200,630` dla
  miniatur Open Graph).
- **Pułapka — domyślny rozmiar strony PDF (Letter, nie A4)** bez `@page` w CSS źródłowym — patrz
  przepis 11; łatwo przeoczyć przy materiałach dla klienta w Polsce/Europie.
- **Pułapka — konflikt profilu przy wielu uruchomieniach naraz** — patrz przepis 8; zawsze osobny
  `--user-data-dir` z `mktemp -d` przy jakiejkolwiek możliwości współbieżnego uruchomienia.
- **Pułapka — otwarty CDP na adresie publicznym** — patrz przepis 6; krytyczne ryzyko bezpieczeństwa na
  współdzielonym serwerze produkcyjnym, zawsze `127.0.0.1`.
- **Pułapka — brak `--virtual-time-budget` przy treści ładowanej asynchronicznie** (dane z `fetch`,
  animacje startowe, czcionki webowe ładowane z opóźnieniem) — zrzut/PDF może złapać niekompletny stan
  strony bez żadnego komunikatu błędu (patrz przepis 5).
- **Limit — brak natywnego trybu interakcji** (klik, wypełnienie formularza, przewijanie) w samych
  flagach wiersza poleceń — do tego zawsze `playwright`, nie próbuj odtwarzać tego przez CDP ręcznie
  bez wyraźnej potrzeby (Playwright robi to niezawodniej i krócej w kodzie).
- **Komunikaty D-Bus (UPower/NetworkManager) na stderr są nieszkodliwe** — standardowe dla środowiska
  serwerowego bez pełnego środowiska graficznego, nie wpływają na wynik.

## 6. Łączenie z innymi programami serwera

- **`playwright`** — pełna automatyzacja interakcji z przeglądarką (klikanie, formularze, testy E2E),
  własny zarządzany Chromium; ten skill dotyczy tylko bezpośrednich flag samego binarium Chrome.
- **`lighthouse`/`unlighthouse`** — audyt wydajności/dostępności/SEO, sam uruchamia i steruje Chrome
  (w tym przez CDP) — nie odtwarzaj ich logiki ręcznie flagami z tego skilla.
- **`weasyprint`** — HTML→PDF bez potrzeby wykonania JS (szybszy, prostszy start); Chrome for Testing
  tylko wtedy, gdy JS faktycznie wpływa na treść przed wydrukiem (przepis 2 vs. alternatywa).
- **`magick`/`vips`** — dalsza obróbka/porównanie zrzutów ekranu (przepis 10, kadrowanie, optymalizacja).
- **`mutool`/`pdfinfo`** — kontrola wyeksportowanego PDF (liczba stron, rozmiar) po `--print-to-pdf`.

## 7. Weryfikacja wyniku

1. **Komunikat na stdout**: `N bytes written to file PLIK` — potwierdza zapis pliku wyjściowego bez
   polegania wyłącznie na kodzie wyjścia procesu.
2. **Plik istnieje i ma sensowny rozmiar**: `ls -la PLIK` — pusty/bardzo mały plik przy złożonej stronie
   źródłowej sugeruje niekompletne renderowanie (np. brak `--virtual-time-budget`).
3. **Wymiary/format zgodne z oczekiwaniem**: `magick identify PLIK.png` dla zrzutów, `pdfinfo PLIK.pdf`
   dla PDF (liczba stron, rozmiar strony — A4 vs Letter, patrz przepis 11).
4. **Kontrola treści przez `--dump-dom`**: dla materiałów generowanych dynamicznie sprawdź, że
   oczekiwany tekst/element faktycznie znalazł się w wyrenderowanym DOM przed poleganiem na samym
   zrzucie wizualnym.
5. **Kontrola wizualna materiałów klienta**: zawsze bezpośredni podgląd zrzutu przed publikacją — zgodnie
   z zasadą jakości Nexusa (czytelność w 100% i 2×, brak „kiczowatych, płaskich” wyników) automatyczne
   metryki nie wykrywają złego doboru układu/kontrastu/typografii.

## 8. Licencja

Google Chrome for Testing jest udostępniany na tych samych zasadach co Google Chrome — **własnościowa
licencja Google** dla samej przeglądarki (bezpłatna w użyciu, w tym komercyjnym, ale nie open source),
zbudowana na otwartym silniku **Chromium** (licencja BSD). Do celów automatyzacji/testowania (do czego
ta dystrybucja jest dedykowana) użycie jest w pełni dozwolone bez opłat — nie dystrybuuj samego binarium
Chrome for Testing jako części produktu klienta bez sprawdzenia aktualnych warunków Google dla tej
dystrybucji.
