---
name: vivliostyle
description: "vivliostyle — skład publikacji (książki, raporty, księgi znaku) z HTML/Markdown do PDF przez CSS Paged Media (prawdziwy silnik Chrome pod spodem, nie przybliżenie), z obsługą PDF/X do druku (press-ready — patrz pułapka), EPUB, niestandardowych rozmiarów strony, znaczników cięcia i spadu. Sięgaj po ten skill przy „złóż raport/książkę z HTML lub Markdown do PDF z podziałem na strony i numeracją\", „PDF do drukarni z znacznikami cięcia\", „konwertuj manuskrypt Markdown na EPUB\". WAŻNE: flaga `-p`/`--press-ready` (PDF/X) w tej instalacji kończy się nieobsłużonym wyjątkiem — patrz przepis 4."
license: Vivliostyle CLI/Core — licencja AGPL wersji 3 (rdzeń silnika) i MIT (część pakietów CLI) — patrz sekcja 9. Wynikowe publikacje PDF/EPUB nie dziedziczą licencji narzędzia.
---

# vivliostyle — skład publikacji HTML/Markdown do PDF/EPUB przez CSS Paged Media

## 1. Do czego służy i kiedy sięgać

`vivliostyle` składa dokumenty **prawdziwym silnikiem przeglądarki Chrome** (Playwright pod spodem, nie
przybliżony renderer) według specyfikacji **CSS Paged Media** (`@page`, liczniki stron, `break-before`,
marginalia) — różni się to zasadniczo od zwykłej konwersji „HTML do PDF" (np. `weasyprint`), bo obsługuje
**pełny, nowoczesny CSS przeglądarkowy** (flexbox, grid, custom properties) połączony ze specyficznymi dla
druku regułami łamania stron. Wejściem może być pojedynczy plik HTML (`-d`/`--single-doc`) albo **manuskrypt
Markdown** złożony z wielu rozdziałów przez plik konfiguracyjny `vivliostyle.config.js`.

**Kiedy NIE używać i czym zastąpić:**
- **PDF/X gotowy do drukarni przez wbudowaną flagę `-p`** → **w tej instalacji crashuje** (przepis 4,
  potwierdzone: nieobsłużony wyjątek Node.js) — do PDF/X użyj `gs` (Ghostscript, już w zestawie serwera,
  `-dPDFX`) na już wyrenderowanym zwykłym PDF, albo wywołaj `press-ready` **bezpośrednio** (zainstalowany
  i sprawny jako samodzielne narzędzie, przepis 4) z pominięciem zepsutej integracji vivliostyle-cli.
- **Prosty raport bez precyzyjnego składu stron** → `weasyprint`/`quarto` (skille osobne) prostsze i
  szybsze, jeśli nie potrzeba pełnego silnika przeglądarkowego CSS Paged Media.
- **Skład stricte DTP z pełną kontrolą typograficzną (justowanie, dzielenie wyrazów wg reguł języka)** →
  `scribus`/`typst` (skille osobne) bliżej klasycznego DTP; vivliostyle jest najsilniejszy tam, gdzie
  źródło to HTML/Markdown, a chce się zachować nowoczesny CSS.

## 2. Uruchamianie na serwerze Nexusa

```
vivliostyle --version
# cli: 11.3.3
# core: 2.45.1
```
`/danaco-nexus/danaco-programs/bin/vivliostyle`. Napędzany Playwright/Chrome (widoczne w metadanych wynikowego PDF:
`Creator: Vivliostyle.js 2.45.1; Chrome/153.0.8010.36`) — **stosuj `env -u DISPLAY`** przy każdym
wywołaniu `build`/`preview`, zgodnie z ogólną zasadą serwera dla narzędzi opartych o headless Chromium.

**Warunki pracy agenta:** `build --render-mode docker` istnieje w `--help`, ale jest **oznaczone jako
przestarzałe** przez autorów (odsyłacz do issue #823) — nie próbuj go używać, tryb domyślny `local`
(Playwright lokalnie) jest właściwym i jedynym sensownym wyborem na tym serwerze. Narzędzie obsługuje
`--proxy-server`/`--proxy-user`/`--proxy-pass` dla wewnętrznego Playwright — istotne, gdyby złożenie
wymagało pobrania zasobu przez sieć spoza `localhost` (w piaskownicy agenta ruch idzie przez
`127.0.0.1:3128`); dla źródeł czysto lokalnych (najczęstszy przypadek) nieistotne.

## 3. Przegląd kluczowych opcji `build` (potwierdzone `--help`)

| Opcja | Działanie |
|---|---|
| `-c, --config <plik>` | ścieżka do `vivliostyle.config.js` (domyślnie tej nazwy w katalogu bieżącym) |
| `-o, --output <ścieżka>` | plik/katalog wyjściowy (można podać wielokrotnie z różnym `-f`) |
| `-f, --format <format>` | format wyjścia (wywnioskowany z rozszerzenia `-o`, jeśli pominięty) |
| `-d, --single-doc` | wejście to pojedynczy dokument HTML (bez pliku konfiguracyjnego) |
| `-s, --size <rozmiar>` | A5/A4/A3/B5/B4/JIS-B5/JIS-B4/letter/legal/ledger albo własny (`182mm,257mm`) |
| `-m, --crop-marks` | znaczniki cięcia |
| `--bleed <spad>` | wielkość spadu przy znacznikach cięcia (domyślnie 3mm) |
| `-p, --press-ready` | PDF/X-1a gotowy do drukarni — **crashuje w tej instalacji** (przepis 4) |
| `--cmyk` | konwertuje kolory `device-cmyk()` na CMYK w wynikowym PDF |
| `-T, --theme <ścieżka\|pakiet>` | motyw stylów |
| `--css <CSS>` | dodatkowy kod CSS wprost z wiersza poleceń |
| `-t, --timeout <s>` | limit czasu budowy (domyślnie 300 s) |
| `--title`/`--author`/`-l, --language` | metadane dokumentu |
| `--executable-browser <ścieżka>` | własna przeglądarka zamiast wbudowanej Playwright |
| `--proxy-server`/`--proxy-user`/`--proxy-pass` | proxy dla wewnętrznego Playwright |
| `--log-level <poziom>` | `silent`/`info`/`verbose`/`debug` |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Źródło testowe: HTML z `@page { size: A4; margin: 2cm; @bottom-center {content: counter(page);} }` i
`h1 { break-before: page; }` — dwa rozdziały, każdy na osobnej stronie.

**1. Podstawowy skład pojedynczego dokumentu HTML → PDF**
```
env -u DISPLAY vivliostyle build raport.html -d -o raport.pdf
```
Wynik próby: **exit 0**, `raport.pdf` **16 829 B**. Weryfikacja `pdfinfo`: `Pages: 2` (poprawny podział wg
`break-before: page`), `Page size: 595.276 x 841.89 pts (A4)`, `Creator: Vivliostyle.js 2.45.1; Chrome/
153.0.8010.36`, `Tagged: yes` (PDF dostępny/tagowany), `PDF version: 1.7` — potwierdza realny silnik
Chrome pod spodem, nie przybliżenie.

**2. Niestandardowy rozmiar strony ze znacznikami cięcia i spadem**
```
env -u DISPLAY vivliostyle build raport.html -d -o raport-crop.pdf -s A5 -m --bleed 3mm
```
Wynik próby: **exit 0**, `raport-crop.pdf` **20 106 B** (większy niż bez znaczników — dodatkowa
przestrzeń na spad/znaczniki wokół strony właściwej) — gotowe do przekazania drukarni bez ręcznego
dodawania znaczników w osobnym programie.

**3. EPUB zamiast PDF**
```
env -u DISPLAY vivliostyle build raport.html -d -o raport.epub -f epub
```
Wynik próby: **exit 0**, `raport.epub` **1929 B**, potwierdzone `file`: `EPUB document`. Ostrzeżenie w
logu: `No table of contents document was found... enable toc option` — informacyjne, nie blokuje budowy,
ale dla realnej publikacji EPUB warto włączyć `toc` w konfiguracji (nie w trybie `-d`/pojedynczego pliku).

**4. Pułapka krytyczna: `-p`/`--press-ready` (PDF/X) crashuje — zdiagnozowane źródło problemu**
```
env -u DISPLAY vivliostyle build raport.html -d -o raport-press.pdf -p
```
Wynik próby: **exit 1**, budowa PDF przechodzi w całości (`Building PDF`, `Processing PDF`), ale na etapie
`Running press-ready` — surowy, nieobsłużony wyjątek Node.js: `node:internal/modules/run_main... 
triggerUncaughtException... null` (dosłownie `null` jako treść błędu — bezużyteczne dla diagnozy bez
dalszego dochodzenia). **Zdiagnozowano dokładniej:** pakiet `press-ready` **jest** zainstalowany
(`node_modules/press-ready`, `node_modules/.bin/press-ready`) i **działa poprawnie jako samodzielne
narzędzie** — sprawdzone bezpośrednio: `press-ready --version` → `4.0.3`, `press-ready --help` działa,
pokazuje podpolecenia `build`/`lint`. **Wniosek: usterka leży w warstwie integracji** — sposobie, w jaki
`vivliostyle-cli` 11.3.3 programowo wywołuje `press-ready` 4.0.3 wewnętrznie, nie w samym `press-ready` ani
w braku zależności. **Obejście:** dla PDF/X albo (a) wywołaj `press-ready build` bezpośrednio na już
złożonym zwykłym PDF (wymaga własnej konfiguracji press-ready, poza zakresem tego skilla), albo (b) użyj
`gs -dPDFX` (Ghostscript, już w zestawie serwera) na zwykłym wyniku z przepisu 1/2, albo (c) zgłoś/sprawdź
aktualizację `vivliostyle-cli` w przyszłości — ten konkretny problem może zniknąć wraz z nowszą wersją
łączącą się poprawnie z zainstalowaną wersją `press-ready`.

**5. Niestandardowy CSS wprost z wiersza poleceń**
```
env -u DISPLAY vivliostyle build raport.html -d -o raport-css.pdf --css "h1 { color: red !important; }"
```
Wynik próby: **exit 0**, `raport-css.pdf` **16 847 B** (nieznacznie inny rozmiar niż przepis 1, zgodny z
dodatkową regułą stylu) — przydatne do szybkiej korekty stylu bez modyfikowania źródłowego pliku HTML,
np. do podmiany koloru marki na życzenie klienta bez przebudowy źródła.

**6. Scaffolding konfiguracji (`init`) — ujawnia strukturę projektu książki**
```
vivliostyle init --title "Ksiazka Testowa" --author "Agent" -l pl -s A5
cat vivliostyle.config.js
```
Wynik próby: **exit 0**, wygenerowany `vivliostyle.config.js` z polami `title`, `author`, `language: "pl"`,
`size: "A5"`, `browser: "chrome@153.0.8010.36"`, `image: "ghcr.io/vivliostyle/cli:11.3.3"` (dla
nieużywanego trybu docker) i `entry: ["manuscript.md"]` — konfiguracja **z góry zakłada** manuskrypt
Markdown jako format źródłowy wieloplikowej książki, nie HTML.

**7. Budowa książki wieloplikowej z Markdown przez konfigurację**
```
# manuscript.md z dwoma naglowkami `#` (rozdzialami)
env -u DISPLAY vivliostyle build -c vivliostyle.config.js
```
Wynik próby: **exit 0**, log potwierdza przetwarzanie `manuscript.md` po tytułach rozdziałów (`INFO
manuscript.md Rozdzial pierwszy`), plik wyjściowy nazwany automatycznie wg pola `title` z konfiguracji:
`Ksiazka Testowa.pdf` (ze spacją w nazwie, dosłownie z pola `title`) — **bez podawania `-o`**, narzędzie
samo wybiera nazwę pliku na podstawie metadanych, warto o tym pamiętać przy automatyzacji (szukaj pliku po
wzorcu `*.pdf`, nie po sztywnej nazwie, jeśli `-o` nie jest jawnie podane).

**8. Podpolecenie `theme` — tworzenie i walidacja pakietów motywów**
```
vivliostyle theme --help
```
Wynik próby: dwa podpolecenia — `create` (szkielet nowego pakietu motywu) i `validate` (sprawdzenie
poprawności istniejącego pakietu) — przydatne przy budowaniu **wielokrotnie używanego** motywu marki
(spójna typografia/kolory) do zastosowania przez `-T`/`--theme` w wielu różnych publikacjach tego samego
klienta, zamiast kopiowania tych samych reguł CSS do każdego dokumentu osobno.

**9. Weryfikacja wyniku przez `pdfinfo` — metryki jako dowód poprawności**
```
pdfinfo raport.pdf
```
Wynik próby (przepis 1): pełny zestaw metadanych łącznie z **dokładnym rozmiarem strony w punktach**,
liczbą stron, wersją PDF i silnikiem renderującym — dobra, szybka, niezależna od samego vivliostyle metoda
potwierdzenia, że złożony dokument ma oczekiwaną liczbę stron/rozmiar/orientację, zanim przekaże się go
dalej (np. do drukarni albo klientowi).

**10. Pułapka: `--title`/`--author`/`-l` nie działają w trybie `-d` (pojedynczy dokument)**
```
env -u DISPLAY vivliostyle build raport.html -d -o raport-meta.pdf --title "Tytul z CLI" --author "Autor Testowy" -l pl
pdfinfo raport-meta.pdf | grep Title
```
Wynik próby: **exit 0** (budowa się powiodła), ale `pdfinfo` pokazuje `Title: Vivliostyle Viewer` —
**ani** własny `<title>Raport testowy</title>` z HTML źródłowego (który poprawnie przenosi się do metadanych
PDF w przepisie 1, **bez** tych dodatkowych flag), **ani** wartość `--title "Tytul z CLI"` podana w
poleceniu. Flagi metadanych z `--help` komendy `build` **nie propagują się poprawnie w trybie
`-d`/single-doc** w tej wersji — jeśli potrzebujesz kontrolować tytuł/autora w metadanych PDF, ustaw je
wprost w `<title>`/`<meta name="author">` źródłowego HTML (działa, przepis 1), albo użyj pełnej
konfiguracji projektu (`vivliostyle.config.js`, przepisy 6-7), gdzie te same pola **są** czytane poprawnie —
**potwierdzone bezpośrednio**: `pdfinfo` na pliku z przepisu 7 (zbudowanym z konfiguracji zawierającej
`title: "Ksiazka Testowa"`, `author: "Agent"`) pokazuje dokładnie `Title: Ksiazka Testowa` / `Author:
Agent` — pełna zgodność. Rozbieżność jest więc specyficzna dla trybu `-d`/pojedynczego dokumentu z flagami
CLI, nie dla mechanizmu metadanych w ogóle — nie licz na te same flagi w trybie pojedynczego dokumentu,
ale ufaj im bez zastrzeżeń w trybie opartym na pliku konfiguracyjnym.

**11. Wiele formatów wyjściowych jednym poleceniem**
```
env -u DISPLAY vivliostyle build raport.html -d -o rapmulti.pdf -f pdf -o rapmulti.epub -f epub
```
Wynik próby: **exit 0**, oba pliki powstają w jednym wywołaniu — `rapmulti.pdf` **12 168 B** i
`rapmulti.epub` **1550 B** — zgodnie z opisem w `--help` („This option can be specified multiple, then
each -o options can be supplied one -f option") — jedna renderowanie źródła, dwa formaty naraz, zamiast
dwóch osobnych, wolniejszych wywołań `vivliostyle build`.

**12. Kierunek czytania od prawej do lewej (`--reading-progression rtl`)**
```
env -u DISPLAY vivliostyle build raport.html -d -o raport-rtl.pdf --reading-progression rtl
```
Wynik próby: **exit 0**, budowa przechodzi bez błędu — flaga akceptowana i nie psuje kompilacji (przydatne
do publikacji w językach RTL, np. arabski/hebrajski, choć nie weryfikowano tu wizualnie faktycznego
odbicia układu, tylko brak błędu przy jej użyciu).

**13. `--timeout` — nie zaobserwowano przekroczenia na trywialnym dokumencie**
```
env -u DISPLAY vivliostyle build raport.html -d -o raport-to.pdf -t 1
```
Wynik próby: mimo ekstremalnie krótkiego limitu (**1 sekunda**), budowa **zakończyła się sukcesem** (exit
0) — dla tak prostego, dwustronicowego dokumentu testowego cały cykl (start przeglądarki, render,
przetworzenie PDF) najwyraźniej mieści się poniżej 1 s. **Nie testowano** rzeczywistego wyzwolenia
przekroczenia limitu (wymagałoby znacznie większego/wolniejszego dokumentu niż dostępny w tej sesji
testowej) — traktuj `--timeout` jako opisane w `--help` zabezpieczenie przed zawieszeniem przy dużych
publikacjach, nie jako coś zweryfikowanego tu empirycznie w praktyce.

## 4a. CSS do druku: co działa w vivliostyle – porównanie z pagedjs-cli (sprawdzone 01.10.2026)

Ten sam plik `references/test-paged-media.html` (A4, marginesy, nagłówek bieżący z `string-set`,
„Strona X z Y” w `@bottom-right`, spis treści z `leader('.') target-counter()`, przypis
`float: footnote`, tabela 89 wierszy z `thead { display: table-header-group }`, `hyphens: auto`,
`lang="pl"`) zbudowany oboma silnikami:

| Funkcja | pagedjs-cli | vivliostyle |
|---|---|---|
| A4, marginesy, `@page :first` | tak | tak |
| `counter(page)` / `counter(pages)` – „Strona 2 z 5” | tak | tak |
| nagłówek bieżący `string-set` + `string()` | tak | tak |
| spis treści `leader('.') target-counter(attr(href), page)` | **nie** – `leader()` nieobsługiwane unieważnia całą deklarację (same tytuły); bez `leader` (`content: ' … ' target-counter(attr(href), page)`) numery stron są | **tak** (`Wprowadzenie……1`, `Wyniki finansowe……3`) |
| przypis `float: footnote` | tak (na dole strony) | tak, z kreską oddzielającą |
| powtarzanie nagłówka tabeli na kolejnych stronach | **nie** | **tak** |
| `text-align: justify` dziedziczony w komórkach tabeli | rozciąga zawartość komórek | poprawnie |
| `hyphens: auto` dla polskiego | **nie dzieli** | **nie dzieli** |
| czas budowy (5 stron) | 1,6 s | 3,1 s |

**Dzielenie wyrazów:** Chromium w obu silnikach nie ma polskich wzorców przenoszenia, więc
justowany tekst ma szerokie odstępy. Rozwiązanie: wstawić miękkie dywizy przed składem –
`dziel-wyrazy plik.html > plik-dz.html` (skill `narzedzia-tekstu-polskiego`; 1360 znaków U+00AD w
0,03 s), po czym wiersze łamią się z dywizem („uwaru-kowania”). Bez tego: `text-align: left` zamiast
`justify`.

Wniosek: raporty ze spisem treści z kropkami prowadzącymi, długimi tabelami i przypisami –
**vivliostyle**; pagedjs-cli – dokumenty bez tabel wielostronicowych, gdy liczy się czas (spis treści
bez `leader()`). Po każdej budowie sprawdź:
`pdfinfo` (A4, liczba stron), `pdftotext -layout` (numeracja i spis treści z numerami), podgląd stron
z tabelą (`pdftoppm -r 50 -png`).

## 5. Jakość, wydajność, pułapki

- **`-p`/`--press-ready` nie działa w tej instalacji** (przepis 4) — najważniejsza pułapka tego narzędzia;
  zawsze miej gotowe obejście (Ghostscript albo bezpośrednie wywołanie `press-ready`), zanim obiecasz
  klientowi PDF/X jednym poleceniem.
- **`--title`/`--author`/`-l` nie działają w trybie `-d`** (przepis 10) — ustaw metadane w `<title>`/`<meta>`
  źródłowego HTML zamiast liczyć na te flagi w trybie pojedynczego dokumentu.
- **Nazwa pliku wyjściowego domyślnie pochodzi z metadanych `title`, nie z nazwy wejścia** (przepis 7) —
  automatyzacja szukająca wyniku po nazwie powinna albo zawsze podawać jawne `-o`, albo szukać wzorcem
  (`*.pdf` w katalogu roboczym), nie sztywną nazwą.
- **`render-mode docker` jest przestarzały** — nie konfiguruj go mimo obecności w `--help` i w
  wygenerowanym `vivliostyle.config.js` (pole `image`, nieużywane przy domyślnym trybie `local`).
- **Zawsze `env -u DISPLAY`** — silnik Chrome/Playwright pod spodem, ten sam wymóg co inne narzędzia
  headless-przeglądarkowe na tym serwerze.
- **CSS Paged Media daje precyzyjną kontrolę składu, ale wymaga znajomości specyfikacji** (`@page`,
  `break-before`/`break-after`, `counter(page)`, marginalia `@top-center`/`@bottom-center`) — inwestycja w
  naukę tej specyfikacji zwraca się przy wielu dokumentach tego samego typu (raporty cykliczne, kolejne
  wydania książki), gdzie te same reguły CSS działają za każdym razem identycznie.
- **Wydajność:** oba testowane dokumenty (2 strony, prosty CSS) zbudowały się w pojedyncze sekundy — dla
  dłuższych publikacji (setki stron) spodziewaj się znacząco dłuższego czasu (pełny silnik przeglądarki
  renderuje każdą stronę), domyślny limit `--timeout 300` (5 minut) może wymagać podniesienia dla bardzo
  długich książek.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **PDF/X przez obejście:** wynik z przepisu 1/2 → `gs -dPDFX -dBATCH -dNOPAUSE ...` (Ghostscript,
  parametry PDF/X poza zakresem tego skilla, patrz dokumentacja Ghostscript) jako zamiennik zepsutej flagi
  `-p`.
- **Weryfikacja przed wysyłką do drukarni:** `pdfinfo`/`qpdf --check` (już w zestawie serwera) na wyniku
  przed przekazaniem dalej — niezależna kontrola strukturalna PDF, nie polegająca na samym komunikacie
  sukcesu vivliostyle.
- **Źródło Markdown → PDF/EPUB jednym pipeline'em:** `manuscript.md` (przepis 7) jako naturalny punkt
  wymiany z innymi narzędziami operującymi na Markdown (np. wygenerowanym przez inny skill dokumentacyjny)
  — jeden manuskrypt, wiele formatów wyjściowych przez zmianę tylko `-f`/`-o`.
- **Motywy wielokrotnego użytku:** `vivliostyle theme create` (przepis 8) → dystrybucja tego samego pakietu
  motywu między wieloma projektami/zadaniami tego samego klienta dla spójnej identyfikacji wizualnej
  wszystkich jego publikacji.

## 7. vivliostyle na tle innych generatorów PDF z HTML/Markdown na serwerze

| Narzędzie | Silnik | Mocna strona | Słabość względem vivliostyle |
|---|---|---|---|
| `vivliostyle` (ten skill) | prawdziwy Chrome (Playwright) | pełny nowoczesny CSS + CSS Paged Media, EPUB | `-p`/PDF/X zepsute (przepis 4) |
| `weasyprint` (skill osobny) | własny silnik CSS 2.1/częściowo CSS3 | szybszy start, prostszy, dobra kontrola CMYK/ICC | brak pełnego CSS3 (flexbox/grid ograniczone) |
| `quarto` (skill osobny) | Pandoc + Typst | jedno źródło do HTML/PDF/DOCX/prezentacji naraz | PDF przez LaTeX zwykle niedziałający na tym serwerze; Typst nie jest CSS |
| `scribus`/`typst` | własny silnik składu | pełna kontrola typograficzna DTP | nie przyjmują HTML/CSS jako wejścia wprost |

Praktyczna reguła wyboru: jeśli źródło to **HTML/CSS pisany świadomie pod przeglądarkę** (z flexbox/grid/
zmiennymi CSS) i zależy na **wiernym** renderowaniu tego CSS w PDF — `vivliostyle`. Jeśli źródło to prosty
Markdown/HTML bez zaawansowanego CSS i liczy się szybkość/prostota — `weasyprint`/`quarto`. Żadne z tych
narzędzi nie jest uniwersalnie „lepsze" — dobór zależy od tego, co dokładnie zawiera źródło i jak bardzo
krytyczna jest wierność renderowania nowoczesnego CSS względem szybkości/prostoty konfiguracji.

## 8. Scenariusz: raport kwartalny klienta jako PDF gotowy do wysyłki i archiwum EPUB

Zlecenie „przygotuj raport kwartalny w PDF do wysyłki mailem i EPUB do wewnętrznego archiwum": (1) napisz
treść w HTML z regułami `@page`/`break-before` dla podziału na sekcje (albo w Markdown + config, przepis
7, jeśli treść ma naturalną strukturę rozdziałów); (2) `vivliostyle build ... -o raport.pdf` (przepis 1) —
PDF do wysyłki; (3) `vivliostyle build ... -o raport.epub -f epub` (przepis 3) — wersja EPUB do archiwum
(ten sam manuskrypt, inny format, bez przepisywania treści); (4) `pdfinfo raport.pdf` (przepis 9) —
kontrola liczby stron przed wysyłką, żeby uniknąć wysłania ucietego/pustego dokumentu przez błąd w CSS.
Jeśli klient dodatkowo wymaga PDF/X do drukarni fizycznej kopii — patrz obejście z przepisu 4/sekcji 6,
**nie** poleganie na wbudowanej fladze `-p`.

## 9. Rozmiary papieru — pełna lista presetów

Potwierdzone w `--help` (`-s, --size`): `A5, A4, A3, B5, B4, JIS-B5, JIS-B4, letter, legal, ledger`, oraz
rozmiar własny jako para wartości oddzielona przecinkiem (`182mm,257mm` albo `8.5in,11in`) — pokrywa
zarówno standardy europejskie/ISO, japońskie (JIS-B), jak i amerykańskie (letter/legal/ledger), co ma
znaczenie przy publikacjach kierowanych na różne rynki geograficzne klienta.

## 10. Licencja

**Vivliostyle Core** (silnik składu): **GNU Affero General Public License w wersji 3** (AGPL v3) — najbardziej
restrykcyjna z powszechnych licencji copyleft, wymaga udostępnienia źródeł nawet przy użyciu **wyłącznie
sieciowym** (SaaS) zmodyfikowanej wersji. **Vivliostyle CLI** (narzędzie wiersza poleceń w tym skillu) —
część pakietów w ekosystemie CLI jest na licencji **MIT**, ale ponieważ CLI **ładuje i uruchamia** rdzeń
AGPL v3 do faktycznego składu, praktycznie całość działania podlega warunkom AGPL v3 rdzenia. **Kluczowe dla
tej pracy:** licencja AGPL v3 dotyczy **kodu samego narzędzia**, nie plików wynikowych — złożony PDF/EPUB
jest własnością autora treści wejściowej bez żadnych zobowiązań AGPL wynikających z samego faktu użycia
vivliostyle do składu; ograniczenie AGPL miałoby znaczenie tylko przy **redystrybucji/modyfikacji i
udostępnianiu sieciowym samego narzędzia** (np. hostowanie zmodyfikowanej wersji jako usługi dla osób
trzecich), co jest poza zakresem tej pracy (używanie gotowej instalacji serwera do składu dokumentów
klienta).
