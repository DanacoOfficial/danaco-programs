---
name: prezentacje-z-markdown
description: "Paczka dwóch generatorów prezentacji z Markdown — marp (prosty, szybki, eksport PDF/PPTX/PNG/HTML z motywem CSS marki) i slidev (bogatszy silnik z komponentami Vue, animacjami krokowymi, notatkami prowadzącego, eksportem PDF i statyczną stroną SPA). Sięgaj po ten skill, gdy pada „zrób prezentację z tego tekstu\", „slajdy do PDF/PowerPoint z Markdown\", „prosta prezentacja z motywem marki\", „prezentacja z animacjami/komponentami interaktywnymi\" — czyli tworzenie materiału prezentacyjnego z tekstu zamiast ręcznego składania w PowerPoincie/Keynote."
license: marp (Marp CLI/Core/Marpit) — MIT. slidev — MIT. Obie licencje dopuszczają użycie komercyjne bez ograniczeń.
---

# Prezentacje z Markdown: marp, slidev

## 0. Dlaczego te dwa programy razem i który wybrać

Oba tworzą prezentacje z tekstu Markdown zamiast ręcznego składania slajdów w edytorze graficznym, ale
różnią się głębią: **marp** to szybki, lekki konwerter — pojedynczy plik `.md` z separatorami `---`,
gotowe motywy CSS, eksport od razu do PDF/PPTX/PNG/HTML. **slidev** to pełny framework prezentacyjny na
Vue — komponenty interaktywne, animacje krokowe (`v-click`), notatki prowadzącego, tryb prezentera,
serwer MCP do edycji przez agenta, eksport do statycznej strony SPA. Wybór praktyczny: **marp** do szybkich, prostych
prezentacji tekstowych z motywem marki (ostatecznie eksportowanych do PDF/PPTX); **slidev** gdy potrzebne
są animacje krokowe, komponenty kodu z podświetlaniem składni na żywo, notatki prowadzącego, albo gdy
prezentacja ma żyć jako strona internetowa, nie tylko plik do pobrania. Pełne zestawienie kryteriów wyboru
— sekcja 3a.

## 1. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
marp --version
slidev --version
```

Oba: `/danaco-nexus/danaco-programs/bin/<nazwa>` (Node), owijka ustawia `PATH`, `CHROME_PATH`, `PLAYWRIGHT_BROWSERS_PATH`
— oba **wewnętrznie renderują przez headless Chromium** przy eksporcie do PDF/PNG/PPTX (marp) i PDF
(slidev). Praca bezokienna, wyłącznie CPU. **Zastosuj `env -u DISPLAY`** przy każdym wywołaniu obu
narzędzi — ten sam powód co w innych skillach tej partii opartych na headless Chromium (współdzielony,
czasem zawieszony wirtualny ekran `:99`, patrz skill `zasoby-frontend-svg-ikony-czcionki`, sekcja 4).

**Warunki pracy agenta:** katalog roboczy zadania to jedyne miejsce zapisu; `--allow-local-files`
(potrzebne przy osadzaniu lokalnych obrazów/CSS w eksporcie PDF/PPTX marp) jest bezpieczne w piaskownicy,
bo dotyczy tylko plików **wewnątrz** katalogu zadania, nie dowolnego systemu plików; limity `run_program`
(600 s, 40 plików, 1,5 GB) — `slidev build` generuje dziesiątki małych plików JS/CSS bundla (potwierdzone
testem), zbliżając się do limitu liczby plików przy pełnym eksporcie strony statycznej ze złożoną
prezentacją.

## 2. marp — szybkie prezentacje z motywem CSS

### Uruchamianie – stan 01.10.2026 (`NODE_PATH` już niepotrzebne)

Nakładka `/danaco-nexus/danaco-programs/bin/marp` ustawia Node, przeglądarkę (`CHROME_PATH`) i katalog plików
tymczasowych. Sprawdzone 01.10.2026 z katalogu w `$TMPDIR`, **bez** `NODE_PATH`: PDF 1,3 s (2 slajdy,
960×540 pt), PPTX 1,5 s (130 KB), PNG `--images png` (1280×720 px na slajd), HTML 6 z 6 wywołań
udanych – opisywane wcześniej błędy `Cannot find package '@marp-team/marp-core'` i sporadyczne
`Converting 2 markdowns` nie wystąpiły. Gdyby wróciły: `export NODE_PATH=/danaco-nexus/danaco-programs/dokumenty/marp/program/node_modules`
i ponowienie wywołania.

**Jakość slajdu (zasady, które warto egzekwować w treści Markdown):** jedna myśl na slajd; tytuł
zdaniem-wnioskiem („Koszt spadł o 18%”), nie etykietą („Koszty”); do 6 wierszy tekstu i do ok. 40
słów; tekst na rzutnik ≥ 24 pt (motyw `default` spełnia), kontrast ≥ 4,5:1; liczby w tabeli
wyrównane do prawej; obrazy `![bg right:40%](plik.png)` zamiast ściśniętych miniatur. Kontrola: PNG
każdego slajdu (`--images png`) i obejrzenie – przepełniony slajd marp ucina bez ostrzeżenia.

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-o, --output PLIK` | plik wynikowy — rozszerzenie/flaga decyduje o formacie |
| `--pdf`, `--pptx`, `--images png\|jpeg` | eksport do PDF / PowerPoint / obrazów per slajd |
| `--allow-local-files` | zezwól na osadzanie lokalnych obrazów/CSS przy eksporcie (wymagane z lokalnym `--theme`) |
| `--theme PLIK.css` | własny motyw CSS (deklaracja `@theme nazwa` w pliku) |
| `-w, --watch` | przebuduj automatycznie przy zmianie pliku źródłowego |
| `-I, --input-dir KATALOG` | przetwórz cały katalog Markdown/motywów naraz |
| `--pptx-editable` | (eksperymentalne) PPTX z edytowalnym tekstem zamiast obrazów slajdów |
| `--image-scale N` | skala renderowania obrazów/PPTX (domyślnie 1, PPTX domyślnie 2) |
| `-s, --server` | tryb serwera podglądu na żywo |

### Przepisy (przetestowane; `NODE_PATH` w przykładach jest dziś zbędny, nie szkodzi)

**1. HTML podstawowy**
```
export NODE_PATH=/danaco-nexus/danaco-programs/dokumenty/marp/program/node_modules
marp slajdy.md -o wynik.html
```
Wynik próby: **poprawny plik HTML** (samodzielny, z osadzonym CSS/JS Marpit) gotowy do otwarcia w
przeglądarce albo dalszego osadzenia.

**2. Eksport do PDF**
```
marp slajdy.md --pdf -o wynik.pdf --allow-local-files
```
Wynik próby: **4,7 s**, `wynik.pdf` 22 614 B (trzy slajdy testowe: tytuł, lista punktów, blok kodu) — z
ostrzeżeniem informacyjnym `Insecure local file accessing is enabled` (oczekiwane przy
`--allow-local-files`, nie błąd).

**3. Obrazy PNG — jeden plik per slajd**
```
marp slajdy.md --images png -o klatki/klatka.png
```
Wynik próby: trzy pliki `klatka.001.png`, `klatka.002.png`, `klatka.003.png` (numeracja od **001**, nie
000) — po jednym na slajd, gotowe do dalszego montażu (np. jako klatki wideo w `ffmpeg9` przy prezentacji
narracyjnej z lektorem).

**4. Własny motyw CSS marki**
```
marp slajdy.md --theme motyw.css -o z_motywem.html --allow-local-files
```
```css
/* motyw.css */
/* @theme danaco */
@import 'default';
section { background: #0B0D14; color: #E8E6F0; }
h1, h2 { color: #7C5CFF; }
```
Wynik próby: `z_motywem.html` z potwierdzonym (`grep -c "0B0D14"`) osadzonym kolorem tła marki w
wygenerowanym CSS — motyw musi zaczynać się od komentarza `@theme nazwa` i najczęściej `@import` bazowego
motywu Marpit (`default`, `gaia`, `uncover`), a rozszerzenie o własne reguły CSS dla elementów.

**5. Eksport do PowerPoint (PPTX)**
```
marp slajdy.md --pptx -o wynik.pptx --allow-local-files
```
Wynik próby: `wynik.pptx` (172 181 B), poprawny plik PPTX (slajdy jako obrazy o podwójnej rozdzielczości —
domyślny `--image-scale` dla PPTX to 2, nie 1 jak przy zwykłym `--images`) — gotowy do edycji w
PowerPoincie/LibreOffice Impress jako punkt wyjścia, choć tekst w tym trybie to obraz, nie edytowalne pole
tekstowe (do tego eksperymentalne `--pptx-editable`, nietestowane w tej sesji).

**6. Przetworzenie całego katalogu prezentacji naraz (`-I`)**
```
marp -I wsad -o wsad_html
```
Wynik próby: `Converting 2 markdowns...` — tym razem **poprawnie**, bo katalog `wsad/` faktycznie zawierał
dwa pliki (`talia1.md`, `talia2.md`); oba przekonwertowane do `wsad_html/talia1.html` i `talia2.html`. To
zestawienie ujawnia mechanizm usterki z sekcji wyżej: `-o` jako **katalog** jest poprawne przy wielu
plikach wejściowych, a błąd „Output path cannot specify with processing multiple files" pojawia się, gdy
marp **błędnie sądzi**, że przetwarza więcej plików niż podano, mimo `-o` wskazującego pojedynczy plik —
potwierdza to, że przejściowa usterka dotyczy **wykrywania liczby plików wejściowych**, nie samej logiki
`-o`, która działa poprawnie w obu trybach (pojedynczy plik → pojedynczy plik wyjściowy; katalog → katalog
wyjściowy).

**7. Notatki prowadzącego osadzone w PDF jako adnotacje**
```
marp z_notatka.md --pdf --pdf-notes -o z_notatka.pdf --allow-local-files
```
```markdown
# Slajd z notatką
<!-- To jest notatka prowadzącego, niewidoczna na slajdzie -->
```
Wynik próby: **PDF 6506 B** — komentarz HTML na końcu slajdu (ta sama składnia co notatki w `slidev`,
sekcja 3 przepis 5) trafia do PDF jako **adnotacja** (widoczna np. w panelu komentarzy czytnika PDF), nie
jako widoczny tekst na slajdzie — przydatne do przekazania materiału z notatkami dla osoby prowadzącej
prezentację bez ujawniania ich publiczności.

## 3. slidev — prezentacje z komponentami Vue

### Do czego i kiedy

Framework prezentacyjny zbudowany na Vue i Vite — każdy slajd to potencjalnie żywy komponent (kod z
podświetlaniem składni Shiki, wykresy, animacje kroków `v-click`), z trybem prezentera (notatki, timer),
eksportem do PDF/PNG/PPTX i **statycznej strony SPA** gotowej do wdrożenia jako samodzielna witryna
prezentacji (nie tylko plik do pobrania). Ma też wbudowany **serwer MCP** (`slidev mcp`) pozwalający
agentowi AI bezpośrednio odczytywać/edytować slajdy przez protokół Model Context Protocol.

**Kiedy NIE używać:** prosta, tekstowa prezentacja bez potrzeby komponentów interaktywnych → `marp` jest
szybszy do uruchomienia i prostszy w obsłudze; ograniczenia pamięci/czasu przy bardzo dużych prezentacjach
→ bundle Vite (potwierdzone: ponad 500 KB samego JS dla trzyslajdowej prezentacji testowej) rośnie z
liczbą użytych komponentów, nietrywialny narzut względem lekkiego HTML z `marp`.

### Opcje istotne w praktyce (potwierdzone `--help`)
```
slidev [entry]                 # serwer deweloperski (domyślnie slides.md)
slidev build [entry..]         # zbuduj statyczną stronę SPA
slidev export [entry..]        # eksportuj do PDF
slidev export-notes [entry..]  # eksportuj notatki prowadzącego do PDF
slidev format [entry..]        # sformatuj plik Markdown
slidev theme eject             # wyeksportuj bieżący motyw do lokalnych plików (do modyfikacji)
slidev mcp [entry]             # serwer MCP po stdio — agent czyta/edytuje slajdy
```

**Kontrast z `marp` potwierdzony testem:** `slidev` **nie wymaga** ustawiania `NODE_PATH` — wszystkie
przepisy w tej sekcji działały poprawnie z katalogu roboczego zadania bez żadnej dodatkowej zmiennej
środowiskowej. Architektura Vite/Vue, na której zbudowany jest `slidev`, rozwiązuje swoje zależności
inaczej niż dynamiczny import silnika w `marp-cli` — nie zakładaj jednak automatycznie, że każde narzędzie
Node zainstalowane w `/danaco-nexus/danaco-programs/<dziedzina>/<program>/program/node_modules/` będzie równie
bezproblemowe przy wywołaniu z zewnętrznego katalogu; testuj każde nowe narzędzie osobno z katalogu
roboczego zadania, zanim założysz, że po prostu „zadziała".

### Przepisy (przetestowane)

**1. Build statycznej strony SPA**
```
env -u DISPLAY slidev build --out dist-test
```
Wynik próby: **3,5 s** (build Vite: „built in 2.00s"), katalog `dist-test/` z `index.html`, `404.html`,
`_redirects` (gotowe pod Netlify/podobne hostingi statyczne) i `assets/` — pełny bundle JS podzielony na
moduły (Vue ~83 KB gzip 31 KB, Shiki do podświetlania kodu ~222 KB gzip 79 KB, moduły Slidev per funkcja
takie jak notatki/timer/prezenter ładowane osobno). Gotowe do wdrożenia jako samodzielna strona WWW
prezentacji, nie tylko plik do pobrania.

**2. Eksport do PDF**
```
env -u DISPLAY slidev export --output wynik-slidev.pdf
```
Wynik próby: **5,7 s**, `wynik-slidev.pdf` 25 080 B — komunikat `[Slidev] Try the new browser exporter!`
(sugestia alternatywnej metody: uruchomienie serwera deweloperskiego i wizyta pod `/export` w przeglądarce
— przydatne przy potrzebie precyzyjnej, ręcznej kontroli momentu eksportu, ale CLI `export` wystarcza do
automatyzacji w skrypcie agenta).

**3. Formatowanie pliku Markdown (porządkowanie składu)**
```
slidev format slides.md
```
Wynik próby: potwierdzone na pliku z celowo dodanymi nadmiarowymi pustymi liniami i podwójnym separatorem
`---` — `format` **usunął** zbędne puste linie i zduplikowany separator slajdów, normalizując strukturę
pliku bez zmiany treści slajdów. Dobry krok porządkujący po ręcznej, szybkiej edycji tekstu prezentacji
przed commitem/publikacją.

**4. Podkomenda `theme eject` — dostęp do plików motywu**
```
slidev theme eject
```
Struktura potwierdzona `--help` (jedyna podkomenda `theme`) — kopiuje bieżący motyw do lokalnych plików
projektu, umożliwiając modyfikację stylów bezpośrednio zamiast nadpisywania przez zewnętrzny plik CSS —
odpowiednik `--theme` w `marp`, ale zaimplementowany jako pełne „wysunięcie" motywu do edycji zamiast
warstwy nakładki.

**5. Notatki dla slajdu (składnia HTML-komentarza)**
```html
# Slajd drugi
- Punkt A
- Punkt B
<!--
Notatka prowadzącego dla tego slajdu.
-->
```
Struktura potwierdzona dokumentacją wbudowaną Slidev — zwykły komentarz HTML na końcu bloku slajdu staje
się notatką widoczną w trybie prezentera (`slidev` bez `build`/`export`, tryb serwera z widokiem
prezentera) i eksportowalną osobno przez `slidev export-notes`.

## 3a. Porównanie bezpośrednie: kiedy marp, kiedy slidev

| Kryterium | marp | slidev |
|---|---|---|
| Czas do pierwszego wyniku | najszybszy (pojedyncze sekundy, bez bundlingu) | wolniejszy start (Vite bundling, kilka sekund nawet dla 2 slajdów) |
| Motyw marki | CSS wpięty flagą `--theme` | CSS/Vue przez `theme eject` (pełniejsza kontrola, więcej pracy) |
| Komponenty interaktywne/animacje kroków | brak | tak (`v-click`, dowolne komponenty Vue) |
| Notatki prowadzącego | tak (komentarz HTML → `--pdf-notes`) | tak (komentarz HTML → tryb prezentera, `export-notes`) |
| Eksport PDF/PNG/PPTX | tak, wszystkie trzy natywnie | PDF tak; PNG/PPTX pośrednio przez eksport strony |
| Strona internetowa gotowa do wdrożenia | nie (tylko pliki do pobrania) | tak (`build` → statyczna SPA) |
| Serwer MCP do edycji przez agenta | nie | tak (`slidev mcp`) |
| Wymaga `NODE_PATH` | nie (od 01.10.2026 nakładka wystarcza) | nie |
| Rozmiar/złożoność wyjścia | minimalny (jeden plik HTML albo obraz) | większy (bundle JS/CSS, setki KB) |

**Rekomendacja praktyczna:** dla typowej, szybkiej pracy agencyjnej („zrób szybko slajdy z tego tekstu do
PDF") — `marp`. Dla prezentacji, która ma żyć jako interaktywna strona, mieć animacje kroków albo być
edytowana bezpośrednio przez agenta przez MCP — `slidev`.

## 4. Jakość studyjna, wydajność, limity, pułapki (całej paczki)

- **`NODE_PATH` dla `marp`** – dawniej konieczne, sprawdzone 01.10.2026: zbędne (sekcja 2); zostaw w skryptach tylko jako zabezpieczenie.
- **Sporadyczna usterka „2 markdowns" w marp** (sekcja 2) — nieprzewidywalna, ale niegroźna przy prostym
  mechanizmie ponawiania (1–2 próby wystarczają w obserwowanych przypadkach).
- **`env -u DISPLAY` dla obu narzędzi** — jak w innych skillach opartych na headless Chromium tej partii.
- **PPTX z marp to obrazy, nie edytowalny tekst** (sekcja 2, przepis 5) — dobry punkt wyjścia do ręcznej
  dalszej edycji wizualnej w PowerPoincie, ale nie „prawdziwy" edytowalny PPTX bez `--pptx-editable`
  (eksperymentalne, nietestowane).
- **Bundle slidev rośnie z liczbą komponentów** — dla bardzo prostych, czysto tekstowych prezentacji marp
  jest lżejszy i szybszy w budowie; slidev wart swojej wagi dopiero przy realnym wykorzystaniu komponentów/
  animacji/notatek.
- **Limit 40 plików `run_program`** — `slidev build` (przepis 1) generuje kilkanaście-kilkadziesiąt plików
  bundla nawet dla trzyslajdowej prezentacji testowej; przy większej prezentacji rozważ `jako_zip` dla
  wyniku pełnego builda.
- **Wydajność:** `marp` — pojedyncze sekundy per eksport (HTML/PDF/PNG/PPTX, potwierdzone 4,7 s dla PDF
  trzysladjowego); `slidev build`/`export` — podobny rząd wielkości (3,5–5,7 s), z narzutem startu Vite.
  Przy wielu wywołaniach w pętli (np. seria PDF-ów wariantów oferty) narzut startu Node/Chromium per
  wywołanie dominuje nad czasem właściwego renderowania — jeśli zadanie generuje wiele podobnych
  dokumentów naraz, rozważ tryb `-I`/katalogowy (sekcja 2, przepis 6) zamiast osobnego wywołania per plik,
  żeby ograniczyć liczbę uruchomień Chromium.

## 5. Łączenie z innymi programami i weryfikacja wyniku

- **Prezentacja narracyjna z lektorem:** `marp --images png` (klatki per slajd) → `ffmpeg9` (sklejenie
  klatek w wideo z zadanym czasem trwania per slajd) + ścieżka audio z lektora (`piper`/klienci TTS,
  skille osobne) → gotowy film prezentacyjny zamiast statycznego pliku do samodzielnego oglądania.
- **Publikacja strony prezentacji:** `slidev build` → wdrożenie katalogu `dist/` przez `caddy` (serwer WWW
  serwera Nexusa) jako samodzielna podstrona — przewaga nad `marp`, który daje tylko pliki do pobrania, nie
  gotową stronę SPA.
- **Motyw spójny z resztą marki:** te same zmienne kolorów co w `designlang`/systemie projektowym strony
  klienta (skill `design-systemowy` w innym pluginie) — kopiuj wartości hex wprost do `motyw.css` marp albo
  do zmiennych CSS ejectowanego motywu slidev.
- **Weryfikacja wyniku:** `identify`/`file` na PNG/PDF/PPTX (poprawność formatu), otwarcie PDF w
  `mutool draw`/`pdftoppm` do szybkiego podglądu bez GUI, `pdfcpu info wynik.pdf` (liczba stron zgodna z
  liczbą slajdów) jako automatyczna bramka jakości przed wysłaniem materiału klientowi.
- **Dalsza obróbka PDF wynikowego:** `pdfcpu watermark`/`pdfcpu stamp` (skill `pdfcpu`) do dołożenia
  logo/numeracji stron na już wyeksportowanym PDF-ie z prezentacji, jeśli sam motyw CSS marp/slidev nie
  obejmuje takiego elementu; `qpdf`/`pdfcpu optimize` do zmniejszenia rozmiaru finalnego pliku przed
  wysyłką e-mailem.
- **Katalog wielu prezentacji naraz:** `marp -I katalog -o katalog_pdf --pdf` (rozszerzenie przepisu 6,
  sekcja 2) — jeśli katalog zawiera wiele niezależnych plików `.md`, każdy staje się osobnym plikiem PDF w
  katalogu wyjściowym, przydatne przy generowaniu serii podobnych materiałów (np. wariantów oferty dla
  różnych klientów z tego samego szablonu tekstowego).
- **Prezentacja jako część większego dokumentu:** eksport `marp --images png` per slajd → osadzenie
  wybranych slajdów jako ilustracji w dłuższym dokumencie `quarto`/`vivliostyle` (raport z case study
  zawierający fragmenty prezentacji jako obrazy).

## 6. Licencje

- **Marp** (`@marp-team/marp-cli`, `marp-core`, `marpit`): licencja **MIT** — użycie komercyjne bez
  ograniczeń, dowolna liczba prezentacji, brak znaku wodnego czy ograniczeń eksportu.
- **Slidev**: licencja **MIT** — użycie komercyjne bez ograniczeń; motywy społecznościowe (poza
  `@slidev/theme-default` wbudowanym) mogą mieć własne, niezależne licencje — sprawdź konkretny motyw przy
  instalacji dodatkowego pakietu spoza domyślnego zestawu serwera.

Żaden z dwóch programów nie zawiera modeli AI ani danych z osobną licencją. Fonty osadzane przez motywy
(domyślne motywy obu narzędzi używają fontów systemowych/webowych z własnymi, niezależnymi licencjami) —
jeśli motyw marki wymusza niestandardowy krój pisma przez `@font-face`, upewnij się, że licencja tego kroju
pozwala na osadzenie w dokumencie dystrybuowanym do klienta (patrz `/danaco-nexus/danaco-programs/zasoby/kroje` — manifest z
jawnymi warunkami użycia każdego kroju dostępnego na serwerze).
