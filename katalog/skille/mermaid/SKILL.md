---
name: mermaid
description: "Mermaid CLI (mmdc) — rysuje diagramy z tekstowego opisu do SVG/PNG/PDF, dokładnie tym samym silnikiem, którego używają GitHub, GitLab, Notion i większość edytorów Markdown do renderowania bloków ```mermaid```. Polecenie `mmdc` (wersja 11.17.0) na serwerze Danaco. Użyj, gdy treść docelowa MA trafić do Markdown/dokumentacji/repo, gdzie inne narzędzia (GitHub, czytniki dokumentacji) już renderują bloki mermaid natywnie — wtedy diagram w składni Mermaid jest bardziej przenośny niż w innym języku diagramowym; obsługuje flowchart, sekwencję, Gantt, ER, klasy UML, stan, pie chart, mindmap. Konkuruje z `d2` (opisanym w osobnym skillu) — d2 ma ładniejszy domyślny layout i więcej formatów eksportu, ale mermaid wygrywa gdy diagram ma żyć jako kod w pliku .md renderowany przez docelową platformę, nie tylko jako gotowy obraz."
---

# mermaid / mmdc — diagramy z tekstu (silnik Mermaid)

## 1. Do czego służy i mocne strony

Mermaid CLI (`mmdc`, pakiet `@mermaid-js/mermaid-cli`) renderuje diagramy opisane w języku Mermaid do
SVG/PNG/PDF, uruchamiając pod spodem prawdziwą przeglądarkę headless (Puppeteer/Chromium) z biblioteką
`mermaid.js` — dokładnie ten sam silnik, który renderuje bloki ```mermaid``` na GitHub, GitLab, Notion i w
wielu czytnikach Markdown. To kluczowa różnica względem `d2`: diagram napisany w składni Mermaid, wklejony
jako blok kodu w plik `.md`, wyrenderuje się identycznie na GitHub bez żadnego dodatkowego kroku —
`mmdc` służy głównie do wygenerowania gotowego obrazu tam, gdzie platforma docelowa NIE renderuje Markdown
na żywo (PDF, prezentacja, e-mail, strona statyczna bez JS mermaid.js).

**Mocne strony:**

- **Szeroki zestaw typów diagramów**: flowchart, sequence, class (UML), state, ER, Gantt, pie, mindmap,
  gitGraph, journey, quadrant, timeline, sankey — szerszy repertuar „gotowych szablonów" niż D2, który
  skupia się głównie na architekturze/procesach.
- **Zgodność z Markdown** — wejście `.md` z osadzonymi blokami ```mermaid``` jest automatycznie
  wykrywane i każdy diagram renderowany osobno (przepis 5) — wygodne przy dokumentacji trzymanej w repo.
- **4 gotowe motywy** (`default`, `forest`, `dark`, `neutral`) plus pełna konfiguracja JSON
  (`--configFile`) i własny CSS (`--cssFile`) do precyzyjnego dopasowania wyglądu.
- **Eksport SVG/PNG/PDF** z kontrolą tła (w tym przezroczyste), rozdzielczości i skali.
- Renderowanie jest deterministyczne i identyczne z tym, co zobaczy odbiorca na GitHub/GitLab — zero
  niespodzianek przy przenoszeniu diagramu między dokumentacją a wyeksportowanym obrazem.

### Kiedy NIE używać i czym zastąpić

- **Diagram architektury/procesu, który ma wyglądać maksymalnie dopracowanie wizualnie i trafi jako gotowy
  obraz do klienta (nie do repo Markdown)** — `d2` ma zauważalnie ładniejszy domyślny layout (lepszy
  automatyczny routing krawędzi, więcej motywów kolorystycznych, więcej kontroli stylu per-element) i więcej
  formatów wyjścia (w tym PPTX). Dla materiału klienckiego/prezentacyjnego rozważ `d2` jako pierwszy wybór.
- **Diagram, który MA żyć jako kod renderowany przez docelową platformę** (GitHub README, dokumentacja w
  Notion/GitLab, komentarz PR) — tu Mermaid wygrywa, bo platforma wyrenderuje go sama z samego kodu tekstowego
  bez potrzeby generowania i utrzymywania osobnego pliku obrazu.
- **Diagram Gantta z realnym, złożonym harmonogramem projektu (zależności, zasoby, kamienie milowe)** —
  Mermaid ma podstawowy `gantt`, ale do zaawansowanego planowania lepiej dedykowane narzędzie zarządzania
  projektem; sam render obrazkowy Mermaid wystarcza tylko do prostych harmonogramów poglądowych.
- **Bardzo duże/złożone diagramy** (dziesiątki węzłów z gęstą siatką połączeń) — layout Mermaid (oparty na
  starszej wersji dagre) czasem gubi się przy dużej złożoności (nakładające się krawędzie); `d2` z silnikiem
  `tala` radzi sobie lepiej z routingiem w takich przypadkach.

## 2. Uruchamianie na serwerze Nexusa

- Polecenie: `mmdc` w `/danaco-nexus/danaco-programs/bin` (PATH).
- Wersja: **11.17.0** (`mmdc --version`).
- **Ważne technicznie**: `mmdc` uruchamia pod spodem **Puppeteer z przeglądarką Chromium headless**
  (widoczne w śladach błędów jako `puppeteer-core`/`CdpPage` — potwierdzone w testach) — to zdecydowanie
  cięższy proces niż czysty kompilator jak `d2`, bo za każdym wywołaniem startuje i zamyka się instancja
  przeglądarki. Mimo to czasy testowe (rozdz. 4) wciąż mieściły się w granicach 0,7–1,6 s na diagram —
  akceptowalne dla pojedynczych/kilku diagramów, ale przy masowym generowaniu wielu diagramów naraz
  rozważ opcję `--jobs` (domyślnie połowa dostępnych rdzeni) i ewentualne ograniczenie równoległości na
  współdzielonym serwerze.
- **Krytyczne w piaskownicy agenta (`run_program`)**: bez dodatkowej flagi `mmdc` tam pada — Puppeteer
  próbuje uruchomić Chromium z własną piaskownicą procesu, na co bwrap nie daje uprawnień, i proces
  kończy się błędem uruchomienia Chromium (`ChildProcess.onClose`, kod 2, bez pliku wyjściowego); zmienna
  `ELECTRON_DISABLE_SANDBOX` (ustawiana przez środowisko zadania) nie wystarcza, bo to ustawienie Electrona,
  nie flaga Chromium przekazywana przez Puppeteer. Poprawka (sprawdzona w piaskownicy identycznej z
  `run_program`): plik konfiguracyjny Puppeteer z flagą `--no-sandbox` i flaga `-p`/`--puppeteerConfigFile`
  do każdego wywołania `mmdc`:
  ```bash
  echo '{"args":["--no-sandbox"]}' > pcfg.json
  mmdc -p pcfg.json -i flowchart.mmd -o flowchart.svg
  ```
  Ten sam plik `pcfg.json` (raz utworzony w katalogu zadania) i flaga `-p pcfg.json` dodane do każdego
  wywołania `mmdc` naprawiają przepisy niżej — sprawdzone bezpośrednio na Przepisach 1 (SVG), 2 (PNG,
  motyw ciemny), 5 (ekstrakcja z Markdown) i 6 (PDF z `-f`), czterech różnych ścieżkach kodu
  eksportu Puppeteer; przyczyna awarii (piaskownica Chromium, nie typ diagramu ani format wyjścia)
  jest wspólna dla każdego wywołania `mmdc`, więc ta sama flaga powinna wystarczyć też w pozostałych
  przepisach (3, 4, 7–12). Bez `-p pcfg.json` żaden z przepisów nie zadziała w piaskownicy agenta,
  mimo że w powłoce konta `admin` (bez bwrap) `mmdc` działa też bez tej flagi.
- Brak modeli AI, brak mapy starych/nowych ścieżek dla samego programu — czysty konwerter tekst→obraz.
  `--iconPacks`/`--iconPacksNamesAndUrls` (ikony z Iconify) **pobierają pakiety z internetu** (unpkg.com)
  przy pierwszym użyciu — w piaskownicy zadania z ograniczonym dostępem sieciowym może to się nie udać;
  jeśli potrzebne ikony, sprawdź najpierw czy pośrednik sieciowy pozwala na ten adres, w przeciwnym razie
  zrezygnuj z ikon Iconify w diagramie Mermaid (D2 ma lepsze wsparcie ikon lokalnych, patrz skill `d2`).
- Praca bez okna (Chromium headless, nie wymaga wyświetlacza), CPU. Nie wymaga `nice`/`ionice`/`timeout`
  dla pojedynczych diagramów; dla masowej generacji (dziesiątki diagramów naraz) rozważ ograniczenie
  `--jobs` i `nice -n 19`.

## 3. Przegląd opcji istotnych w praktyce

Wzorzec: `mmdc -i wejście.mmd -o wyjście.svg [opcje]`.

| Opcja | Znaczenie |
|---|---|
| `-i`, `--input <plik>` | wejście: `.mmd`/`.mermaid` (czysty kod diagramu) albo `.md` (Markdown z osadzonymi blokami ```mermaid```) |
| `-o`, `--output <plik>` | wyjście: rozszerzenie decyduje o formacie (`.svg`/`.png`/`.pdf`), albo `.md` przy wejściu Markdown |
| `-t`, `--theme <nazwa>` | `default`/`forest`/`dark`/`neutral` |
| `-b`, `--backgroundColor <kolor>` | np. `transparent`, `white`, `#1a1a2e` (nie dotyczy PDF) |
| `-w`/`-H` | szerokość/wysokość w px (domyślnie 800×600) |
| `-s`, `--scale <liczba>` | współczynnik skali renderowania Puppeteer (wyższa = ostrzejszy PNG w wyższej rozdzielczości) |
| `-c`, `--configFile <plik.json>` | konfiguracja mermaid.js (np. `{"flowchart":{"curve":"basis"}}`) |
| `-C`, `--cssFile <plik.css>` | własny arkusz CSS nakładany na wygenerowaną stronę |
| `-f`, `--pdfFit` | dopasuj rozmiar strony PDF do wymiarów diagramu |
| `-j`, `--jobs <N>` | liczba równoległych renderów przy wielu diagramach (domyślnie połowa rdzeni) |
| `-q`, `--quiet` | wycisz logi — przydatne w skryptach |
| `-a`, `--artefacts <katalog>` | gdzie zapisać wygenerowane obrazy przy wejściu Markdown (domyślnie katalog wyjścia) |

## 4. Przepisy krok po kroku

Testy w `proby/` w katalogu tego skilla. **W piaskownicy agenta każde wywołanie `mmdc` niżej wymaga
`-p pcfg.json` (patrz sekcja 2) — bez tej flagi Przepisy 1–12 kończą się błędem uruchomienia Chromium,
nie tylko Przepis 1.**

### Przepis 1 — flowchart podstawowy (schemat procesu/przepływu)

```mermaid
flowchart TD
    A[Klient PWA] -->|WebSocket| B[Serwer Nexus]
    B --> C{Zadanie?}
    C -->|grafika| D[run_program: ffmpeg/gimp]
    C -->|agent| E[Orkiestracja modeli]
    D --> F[Wynik]
    E --> F
```

```bash
echo '{"args":["--no-sandbox"]}' > pcfg.json
mmdc -p pcfg.json -i flowchart.mmd -o flowchart.svg
```

**Wynik próby**: 0,689 s, SVG 18 KB (zmierzone bez `-p` poza piaskownicą; w piaskownicy `run_program`
z `-p pcfg.json` — 10 963 B, poprawny SVG, sprawdzone 29.09.2026) — automatyczny layout drzewa
decyzyjnego z węzłem rozgałęzienia `{Zadanie?}` bez ręcznego pozycjonowania.

### Przepis 2 — diagram sekwencji w motywie ciemnym, tło przezroczyste, PNG

```bash
mmdc -i sekwencja.mmd -o sekwencja_dark.png -t dark -b transparent -w 900 -H 500
```

**Wynik próby**: 1,22 s, PNG 685×355 px, 22,8 KB — motyw ciemny gotowy pod materiały dark-first marki
Nexusa bez ręcznego przestylowania kolorów.

### Przepis 3 — diagram Gantta (harmonogram poglądowy)

```mermaid
gantt
    title Harmonogram wdrożenia skilli
    dateFormat YYYY-MM-DD
    section Pilotaż
    5 skilli          :a1, 2026-09-28, 3d
    section Partie
    Reszta programów  :after a1, 10d
```

**Wynik próby**: 1,56 s (najwolniejszy z testowanych typów — silnik Gantta ma więcej pracy z układem osi
czasu). Wystarczający do poglądowego harmonogramu w dokumentacji projektowej.

### Przepis 4 — diagram klas UML (model obiektowy uproszczony)

```mermaid
classDiagram
    class Agent {
        +String rola
        +wykonaj()
    }
    class Zadanie {
        +String opis
    }
    Agent --> Zadanie: przetwarza
```

**Wynik próby**: 0,895 s. Do pełnej, ścisłej notacji UML z widocznością pól (`+`/`-`/`#`) i pełnym zestawem
relacji (agregacja, kompozycja, dziedziczenie) Mermaid wystarcza do większości potrzeb dokumentacyjnych;
dla bardzo formalnych diagramów UML `plantuml` ma pełniejsze wsparcie notacji.

### Przepis 5 — ekstrakcja i render wszystkich diagramów z pliku Markdown naraz

```bash
mmdc -i dokumentacja.md -o dokumentacja_wynik.md
```

**Wynik próby**: `Found 1 mermaid charts in Markdown input`, wygenerowany `dokumentacja_wynik-1.svg`
(12,3 KB) oraz zaktualizowany `dokumentacja_wynik.md` z odnośnikiem do obrazu zamiast bloku kodu — wzorzec
do „zamrożenia" żywej dokumentacji Markdown (z diagramami renderowanymi na żywo przez GitHub) w statyczną
wersję z gotowymi obrazami (np. do PDF/wysyłki mailem, gdzie odbiorca nie ma renderera Mermaid).

### Przepis 6 — eksport do PDF dopasowanego do rozmiaru diagramu

```bash
mmdc -i flowchart.mmd -o flowchart.pdf -f
```

**Wynik próby**: 0,695 s, `PDF document, version 1.4, 1 page(s)` — `-f`/`--pdfFit` dopasowuje stronę PDF
dokładnie do wymiarów diagramu (bez białych marginesów strony A4 wokół małego diagramu).

### Przepis 7 — własna konfiguracja JSON (motyw + kształt krawędzi)

```bash
echo '{"theme":"neutral","flowchart":{"curve":"basis"}}' > config.json
mmdc -i flowchart.mmd -o flowchart_neutral.svg -c config.json
```

**Wynik próby**: 0,73 s — `curve: basis` daje gładsze, zaokrąglone krawędzie zamiast domyślnych łamanych
linii prostych; pełna lista opcji konfiguracyjnych mermaid.js (kolory, czcionki, odstępy) w dokumentacji
projektu Mermaid — przydatne, gdy trzeba precyzyjnie dopasować wygląd bez pisania własnego CSS.

### Przepis 8 — diagram ER (model danych, prostszy niż `sql_table` w D2)

```mermaid
erDiagram
    UZYTKOWNIK ||--o{ ZAMOWIENIE : sklada
    ZAMOWIENIE ||--|{ POZYCJA : zawiera
```

**Wynik próby**: 0,685 s — notacja kardynalności (`||--o{`, `||--|{`) czytelna od razu w kodzie źródłowym,
dobra do szkicu relacji encji w dokumentacji bazy danych.

### Przepis 9 — wykres kołowy (statystyki/proporcje w dokumentacji)

```mermaid
pie title Rozkład programów wg działu
    "Grafika" : 45
    "Audio" : 20
    "Dane" : 30
    "Devops" : 15
```

**Wynik próby**: 0,701 s — szybki sposób na wizualizację prostych proporcji bezpośrednio w dokumentacji
Markdown bez generowania osobnego wykresu przez bibliotekę danych.

### Przepis 10 — diagram stanu (maszyna stanów, cykl życia zadania)

```mermaid
stateDiagram-v2
    [*] --> Oczekuje
    Oczekuje --> Wykonuje: start
    Wykonuje --> Zakonczone: sukces
    Wykonuje --> Blad: awaria
    Blad --> Oczekuje: ponow
    Zakonczone --> [*]
```

**Wynik próby**: 0,68 s — czytelny sposób udokumentowania cyklu życia zadania/procesu (np. stanów zadania w
kolejce agenta) bezpośrednio jako kod w repo.

### Przepis 11 — walidacja błędnej składni przed publikacją (kontrola w pipeline)

```bash
mmdc -i diagram.mmd -o diagram.svg > log.txt 2>&1
if [ $? -ne 0 ]; then echo "Błąd składni Mermaid:"; grep -i "error" log.txt; fi
```

**Wynik próby**: dla celowo błędnego wejścia (`to nie jest poprawny mermaid {{{`) — kod wyjścia **1**,
komunikat `UnknownDiagramError: No diagram type detected matching given configuration...`, **brak pliku
wyjściowego**. Czysty, jednoznaczny sygnał błędu do automatycznej kontroli w skrypcie agenta — dokładnie
w przeciwieństwie do niektórych narzędzi, które zapisują częściowy/pusty plik mimo błędu.

### Przepis 12 — generowanie wielu diagramów wsadowo z kontrolą równoległości

```bash
for f in diagramy/*.mmd; do
  mmdc -i "$f" -o "svg/$(basename "${f%.mmd}").svg" -q &
done
wait
```

Przy większej liczbie diagramów naraz warto ograniczyć wbudowaną flagą `-j`/`--jobs` zamiast pełnej
równoległości powłoki (`&`+`wait` powyżej odpala tyle procesów Chromium ile plików — na współdzielonym
serwerze lepiej przetwarzać pojedynczo w pętli sekwencyjnej albo małymi grupami, żeby nie uruchomić
dziesiątek instancji Chromium naraz).

## 4b. SVG, który działa poza przeglądarką, i styl marki (sprawdzone 01.10.2026)

**Pułapka, która psuje dokumenty: etykiety HTML w SVG.** Domyślnie `mmdc` wpisuje tekst węzłów jako HTML
w `<foreignObject>` (prosty flowchart z 4 węzłami: 14 elementów `foreignObject`). Przeglądarka to
pokaże, ale `rsvg-convert`, `resvg`, Inkscape, LibreOffice, PowerPoint i większość konwerterów SVG→PDF
**nie renderują foreignObject — wychodzą puste prostokąty bez tekstu** (sprawdzone: `rsvg-convert f.svg`
→ same kształty). Gdy SVG ma trafić gdziekolwiek poza stronę WWW, wyłącz etykiety HTML:

```bash
echo '{"args":["--no-sandbox"]}' > pcfg.json
mmdc -q -p pcfg.json -c /danaco-nexus/danaco-programs/katalog/skille/mermaid/references/motyw-ciemny-marki.json \
     -b '#0B0D14' -i f.mmd -o f.svg            # 0 × foreignObject, tekst jako <text>/<tspan>
```
Plik `references/motyw-ciemny-marki.json` (przetestowany): `htmlLabels:false` (globalnie i dla
`flowchart`), `theme:"base"` i `themeVariables` w barwach marki (`primaryColor #1d1b4b`, tekst `#E8E6F0`,
obrysy i linie `#7C5CFF`, `edgeLabelBackground #0B0D14`, `fontFamily "Noto Sans"`). Dalsze konwersje:
- `resvg --sans-serif-family "Noto Sans" f.svg f.png` — poprawnie, ze spacjami;
- `rsvg-convert f.svg` — **gubi spacje między słowami** etykiet (mermaid dzieli tekst na `<tspan>` z
  wiodącą spacją: „Zamówienieklienta”) — do tych plików używaj resvg;
- PNG/PDF najlepiej generować wprost z `mmdc` (`-o f.png -s 2`, `-o f.pdf -f`): PDF ma tekst wektorowy
  i osadzony krój (`pdffonts`: `Arimo`, gdy nie podano `fontFamily`; `pdftotext` zwraca „Zamówienie klienta”).

**Motyw marki zamiast `-t dark`**: wbudowane motywy (`default/dark/forest/neutral`) mają własną paletę;
tylko `theme:"base"` respektuje `themeVariables`. Zmieniaj zmienne, nie CSS (`-C`) — CSS nie przenosi się
do PNG/PDF tak przewidywalnie. Najczęściej potrzebne: `primaryColor` (wypełnienie węzłów),
`primaryTextColor`, `primaryBorderColor`, `lineColor`, `edgeLabelBackground`, `fontFamily`, `fontSize`.

**Kryteria czytelności diagramu Mermaid** (praktyka redakcyjna):
- flowchart do ok. 15–20 węzłów; większy podziel na podprocesy (`subgraph`) albo osobne diagramy;
- etykieta węzła 1–4 słowa (czasownik + rzeczownik dla kroków procesu, pytanie z „?” dla decyzji),
  etykiety krawędzi tylko przy rozgałęzieniach (`tak`/`nie`);
- kierunek: `LR` dla procesów do slajdu/strony poziomej, `TD` dla drzew i dokumentów A4;
- PNG do dokumentu w `-s 2` (tu: 1350×340 px z diagramu 675 px szerokości) — tekst ostry przy 100% i 2×;
- kontrola: `grep -c foreignObject plik.svg` = 0 dla plików poza WWW, `pdftotext` zwraca etykiety,
  obejrzenie PNG w docelowej szerokości.

## 5. Jakość studyjna, wydajność, limity i pułapki

- **Pułapka krytyczna — piaskownica agenta bez `-p pcfg.json` (`{"args":["--no-sandbox"]}`)**: `mmdc` pada
  przy starcie Chromium (kod 2, brak pliku wyjściowego), niezależnie od tego, który przepis wywołujesz —
  patrz sekcja 2.
- **Każde wywołanie startuje i zamyka Chromium headless** — narzut startowy (~0,4–0,6 s) dominuje przy
  prostych diagramach; przy dziesiątkach diagramów w pipeline'ie ten narzut się sumuje. Dla dużej liczby
  diagramów rozważ generowanie ich w jednym wywołaniu z wejściem `.md` zawierającym wiele bloków (jeśli
  layout dokumentu na to pozwala) zamiast osobnego wywołania `mmdc` na każdy.
- **Ikony Iconify (`--iconPacks`) wymagają pobrania z internetu** przy pierwszym użyciu — w piaskownicy
  zadania może się nie udać; do lokalnych ikon bez sieci lepiej `d2` z lokalnymi plikami SVG.
- **Błąd składni = kod wyjścia 1, brak pliku wyjściowego** — czyste zachowanie do automatycznej kontroli
  (przepis 11), ale zawsze sprawdzaj kod wyjścia, ślad błędu w stderr bywa długi (stack trace Puppeteer) i
  właściwy komunikat (`UnknownDiagramError` itp.) trzeba wyłowić z środka logu.
- **Layout mniej dopracowany niż `d2`** dla złożonych diagramów architektury — dla materiału klienckiego
  o dużej złożoności strukturalnej rozważ `d2` (patrz „kiedy NIE używać" wyżej).
- **Domyślna rozdzielczość 800×600** bywa za mała dla diagramów z dużą liczbą węzłów — zawsze dostosuj
  `-w`/`-H` albo `-s` (skala) do faktycznej zawartości, inaczej tekst w węzłach może wyjść nieczytelnie mały
  po przeskalowaniu w dół przy wstawieniu do dokumentu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuchy:**

1. **Dokumentacja projektu**: diagram Mermaid osadzony bezpośrednio w plikach `.md` repozytorium (renderuje
   się natywnie na GitHub) → `mmdc -i dok.md -o dok_pdf.md` (zamrożenie do obrazów) → `pandoc`/`weasyprint`
   (złożenie w PDF do wysyłki poza repo).
2. `mmdc` (SVG) → `svgo` (optymalizacja) → wstawienie na stronę WWW.
3. Diagram wygenerowany programowo przez agenta na podstawie struktury projektu (wynik `fd`/`madge`) →
   zapis jako `.mmd` → `mmdc` → SVG/PNG do dokumentacji (`architektura-i-dokumentacja`).
4. Dla materiału klienckiego wysokiej jakości wizualnej: porównaj wynik z tym samym diagramem zbudowanym w
   `d2` i wybierz lepiej wyglądającą wersję — obie umiejętności (`mermaid`, `d2`) warto mieć pod ręką i
   dobierać wg kontekstu (repo Markdown → mermaid, materiał prezentacyjny → d2).

**Weryfikacja wyniku:**

- **Kod wyjścia** — 0 = sukces, 1 = błąd składni z czytelnym `UnknownDiagramError`/innym komunikatem w
  logu (patrz przepis 11); zawsze sprawdzaj przed poleganiem na istnieniu pliku wyjściowego.
- **`identify plik.png`** / rozmiar SVG — kontrola, że wynik nie jest pusty/0×0.
- **Liczba wygenerowanych plików przy wejściu Markdown** — komunikat `Found N mermaid charts` powinien
  zgadzać się z oczekiwaną liczbą bloków ```mermaid``` w dokumencie źródłowym.
- **Kontrola wizualna** — szczególnie ważna przy diagramach z dużą liczbą węzłów, gdzie layout może
  nieoczekiwanie nałożyć etykiety na siebie; zawsze obejrzyj wynik przed wstawieniem do materiału klienckiego.

## 7. Licencja

Mermaid (biblioteka i CLI) jest wydawany na licencji **MIT** — pełne użycie komercyjne bez ograniczeń.
Puppeteer i Chromium używane pod spodem do renderowania również na licencjach wolnych (Apache 2.0 / BSD),
bez dodatkowych ograniczeń dla użycia jako narzędzie przetwarzania wsadowego na serwerze.
