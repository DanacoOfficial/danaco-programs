---
name: pagedjs-cli
description: "Renderuje HTML + CSS Paged Media (reguły @page, liczniki stron, spisy treści) do PDF przez Chromium headless, silnikiem Paged.js. Sięgaj po ten skill, gdy dokument (księga znaku, raport, broszura, regulamin z numeracją) ma być składany jak strona WWW — pisany w HTML/CSS ze stylistą znającym CSS, a nie w edytorze DTP — i potrzebuje typowych cech drukowanego dokumentu: numeracji stron, nagłówków/stopek powtarzalnych na każdej stronie, podziału na rozdziały od nowej strony, automatycznego spisu treści. Nie do prostego HTML→PDF bez cech Paged Media (do tego wystarczy `weasyprint`, lżejszy i bez Chromium) ani do składu od zera bez HTML jako źródła (do tego `scribus`/`typst`)."
---

# pagedjs-cli — HTML + CSS Paged Media → PDF przez Chromium

## 1. Do czego służy i kiedy sięgać

`pagedjs-cli` łączy dwie rzeczy: bibliotekę **Paged.js** (implementację specyfikacji CSS Paged
Media — `@page`, liczniki `counter(page)`/`counter(pages)`, marginalia `@top-center`/
`@bottom-center`, podziały `break-before`/`break-after`) i **Chromium headless** (przez Puppeteer)
jako silnik renderujący. Efekt: strona internetowa napisana zwykłym HTML/CSS zamienia się w
wielostronicowy dokument PDF z numeracją, nagłówkami powtarzalnymi i logiką podziału rozdziałów —
bez pisania w LaTeX-u ani klikania w DTP.

**Mocne strony:**
- **Znajomy warsztat webowy** — stylista/programista piszący CSS na co dzień nie musi uczyć się
  nowego języka składu; klasy, zmienne CSS, flexbox/grid działają tak samo jak na stronie WWW.
- **Prawdziwe reguły Paged Media**: liczniki stron, `@page` z różnymi marginesami dla stron
  parzystych/nieparzystych, automatyczne łamanie rozdziałów, generowany spis treści z nagłówków
  (`--outline-tags`, potwierdzone testem w sekcji 5 jako prawdziwe zakładki PDF, nie tylko wizualny
  spis).
- Eksport pośredniego, **przetworzonego przez Paged.js HTML** (`-x`) do debugowania układu w
  przeglądarce przed generowaniem finalnego PDF.

**Kiedy NIE używać i czym zastąpić:**
- **Zwykły HTML→PDF bez cech Paged Media** (bez numeracji/liczników/marginaliów) — `weasyprint` jest
  lżejszy (nie uruchamia całego Chromium) i szybszy do prostej konwersji.
- **Skład od zera bez źródła HTML** — `scribus` (DTP wizualne) albo `typst` (język składu).
- **Operacje na już istniejącym PDF** (scalanie, spady, hasła) — `pdfcpu`, nie `pagedjs-cli`.
- **Dokument z bardzo dokładną kontrolą typograficzną na poziomie profesjonalnego DTP** (justowanie
  z kontrolą sierotek/bękartów na poziomie znaku, OpenType features) — silnik Chromium ma tu
  ograniczenia typowe dla przeglądarek, nie prawdziwego składu DTP; do księgi znaku to zwykle
  wystarcza, do książki z długim tekstem literackim może nie.

## 2. Uruchamianie na serwerze Nexusa

Polecenie: `/danaco-nexus/danaco-programs/bin/pagedjs-cli`, wersja **0.4.3** (z rejestru — flaga `--version` **nie
istnieje** w tym CLI, potwierdzone testem: `error: unknown option '--version'`; sprawdzaj wersję
przez `package.json` pakietu albo ufaj rejestrowi programów). Node.js + Puppeteer-core sterujący
Chromium serwera (`/danaco-nexus/danaco-programs/bin/chrome`). Bez modeli AI, bez własnej konfiguracji domyślnej.

**Środowisko graficzne**: `pagedjs-cli` uruchamia Chromium headless — nie potrzebuje prawdziwego
ekranu, ale w powłoce może być ustawiona zmienna `DISPLAY` wskazująca na współdzielony serwer X
(`:99` w testowanej sesji). **Zalecenie potwierdzone w tej sesji testowej**: uruchamiaj z `env -u
DISPLAY pagedjs-cli ...`, żeby wymusić prawdziwie bezokienny tryb Chromium niezależny od stanu
współdzielonego ekranu — w testach obie wersje (z `DISPLAY=:99` i bez) dały identyczny wynik, ale
współdzielony ekran bywa zawieszony pod obciążeniem wielu równoległych autorów, więc bezpieczniej
nie polegać na nim w ogóle.

## 3. Warunki pracy agenta (piaskownica)

Katalog roboczy zadania do zapisu, `/danaco-nexus/danaco-programs` do odczytu, `/usr`/`/etc` tylko do odczytu,
sieć wyłącznie przez pośrednika 80/443 — **istotne**, jeśli dokument HTML odwołuje się do zasobów
zewnętrznych (czcionki Google Fonts, obrazy z adresu URL): Chromium musi mieć skonfigurowany
`--proxy-server=http://127.0.0.1:3128` (przez `--browserArgs`) albo dokument powinien mieć **wszystkie
zasoby lokalne** (czcionki/obrazy skopiowane do katalogu zadania) — prościej i pewniej w piaskownicy
o ograniczonym dostępie sieciowym. Tylko CPU. Limity `run_program`: 600 s domyślnie — wystarczające z
dużym zapasem (przepisy w sekcji 5: 1,5–2 s na dokument kilkustronicowy, w tym start Chromium).

## 4. Przegląd opcji istotnych w praktyce

`pagedjs-cli [opcje] plik.html` — `-o PLIK` (wyjście, rozszerzenie `.pdf`/`.html` decyduje o
formacie), `-x`/`--html` (zapisz przetworzony przez Paged.js HTML zamiast/obok PDF — do
debugowania), `-l`/`--landscape`, `-s`/`--page-size ROZMIAR`, `-w`/`--width` + `-h`/`--height` (mm),
`--outline-tags "h1,h2"` (generuje zakładki/spis treści PDF z podanych znaczników nagłówków, z
zachowaniem hierarchii — h1 jako korzeń, h2 jako dzieci), `--style PLIK.css` (dodatkowy arkusz stylu
doklejony przed renderem, bez modyfikacji źródłowego HTML), `--media {print,screen}` (który zestaw
reguł CSS `@media` zastosować — domyślnie `print`), `--forceTransparentBackground` (tło
przezroczyste zamiast białego), `-t`/`--timeout MS` (limit czasu nawigacji Chromium),
`-b`/`--blockLocal`, `-r`/`--blockRemote` (ograniczenia dostępu do zasobów), `--allowedPath`/
`--allowedDomain` (białe listy zamiast pełnej blokady), `--additional-script` (dołożenie tagu
`<script>` przed renderem — np. własny handler Paged.js), `--browserArgs` (dodatkowe flagi
Chromium, przecinkami), `--extra-header` (nagłówek HTTP przy pobieraniu zasobów zdalnych).

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Dokument testowy `ksiega.html`: okładka + dwa rozdziały (`<h1>`) z podrozdziałem (`<h2>`), reguła
`@page { size: A4; margin: 2cm; @bottom-center { content: counter(page) " / " counter(pages); } }`.
Serwer ns341156.

**1. Podstawowa konwersja z numeracją stron**
```
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega.pdf
```
Wynik próby: **1,81 s** (`Rendering 3 pages took ~30 ms` — czas dominuje start Chromium, nie sam
układ), wynik 3 strony, **594,96 × 841,92 pt** (praktycznie dokładne A4, zgodnie z regułą CSS
`size: A4`), 17 424 B. Stopka z licznikiem `counter(page)/counter(pages)` widoczna na każdej stronie
(kontrola wizualna przez `pdftoppm`, sekcja 7).

**2. Spis treści jako prawdziwe zakładki PDF**
```
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega_outline.pdf --outline-tags "h1,h2"
```
Wynik próby: plik wygenerowany poprawnie; weryfikacja `pdfcpu bookmarks export ksiega_outline.pdf
outline.json` potwierdza **prawdziwą, zagnieżdżoną strukturę zakładek PDF**: „Danaco” (okładka),
„Rozdział 1 — Logo” z dzieckiem „Warianty koloru”, itd. — dokładnie hierarchia h1→h2 z dokumentu
źródłowego, gotowa do nawigacji w dowolnym czytniku PDF, nie tylko wizualny spis treści wewnątrz
strony.

**3. Pułapka potwierdzona testem — `--landscape` i `--page-size` nie działają w tej wersji**
```
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega_poziomo.pdf --landscape
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega_a5.pdf --page-size A5
```
Wynik próby: **oba dały dokładnie ten sam rozmiar strony co przepis 1** (594,96 × 841,92 pt) —
żadna z flag nie zmieniła wyniku. **Powtórzono test na dokumencie bez żadnej reguły `@page` w CSS**
(usunięta linia `size: A4`): domyślny wynik bez żadnej flagi to **612,00 × 792,00 pt (dokładnie US
Letter)**, i **ani `--page-size A5`, ani `--landscape` również nic nie zmieniły** względem tego
domyślnego Letter. Wniosek jednoznaczny: w zainstalowanej wersji **0.4.3** flagi `--landscape` i
`--page-size` **nie mają żadnego efektu**, niezależnie od obecności reguł CSS — nie jest to konflikt
CSS-kontra-CLI, tylko nieaktywna funkcja tej wersji. **Jedyny niezawodny sposób kontroli
rozmiaru/orientacji strony to reguła `@page { size: ...; }` bezpośrednio w CSS dokumentu.**

**4. `--width`/`--height` faktycznie zmieniają wynik, ale ze zniekształconą skalą — zweryfikuj zawsze**
```
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega_wlasny.pdf --width 100 --height 150
```
Wynik próby: rozmiar strony **75,12 × 113,04 pt** — w przeciwieństwie do przepisu 3, ta para flag
**faktycznie zmienia wynik** (inny niż domyślne A4), proporcje 100:150 są zachowane (75,12:113,04 ≈
0,665 ≈ 100:150), ale **wartości bezwzględne nie odpowiadają matematycznie 100×150 mm** (to byłoby
283,5 × 425,2 pt) — wynik jest ok. 3,77× mniejszy niż oczekiwana fizyczna wielkość. Przyczyny tej
rozbieżności nie udało się jednoznacznie ustalić bez czytania źródeł pakietu (możliwy błąd
konwersji jednostek wewnątrz `pagedjs-cli`), ale fakt jest potwierdzony pomiarem. **Praktyczna
zasada**: po użyciu `--width`/`--height` **zawsze zmierz rzeczywisty wynik** (`pdfcpu info`) i w
razie potrzeby skoryguj podawane wartości o zaobserwowany współczynnik, zamiast ufać dosłownie
podanym milimetrom — albo, prościej i pewniej, ustaw rozmiar przez `@page { size: ROZMIARmm
ROZMIARmm; }` w CSS, jak w przepisie 3.

**5. Dodatkowy arkusz stylu bez modyfikacji źródłowego HTML**
```
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega_styl.pdf --style dodatkowy.css
```
Wynik próby: **1,90 s**, plik **16 799 B** (nieco mniejszy niż bazowe 17 424 B — zmiana czcionki na
`sans-serif` dała inny, tu lżejszy zestaw glifów osadzonych w PDF). Przydatne przy jednym źródle
HTML używanym do kilku wariantów wizualnych (np. wersja robocza z widocznymi znacznikami vs finalna)
bez rozdzielania samego dokumentu treści.

**6. Eksport przetworzonego HTML do debugowania układu**
```
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega_przetworzone.html -x
```
Wynik próby: **1,73 s**, plik **963 925 B** — znacznie większy niż źródłowy `ksiega.html` (750 B),
bo Paged.js rozbija dokument na osobne kontenery `.pagedjs_page` (**211 wystąpień** tej klasy w
wyniku — po jednej na każdy wygenerowany fragment layoutu strony) i osadza cały aparat układu
strony. Otwórz ten plik w zwykłej przeglądarce (nie na serwerze — pobierz i obejrzyj lokalnie) do
debugowania, **dlaczego** dany element trafił na złą stronę, zanim wygenerujesz finalny PDF.

**7. Pułapka potwierdzona testem — `--blockRemote` może zawiesić render błędem zamiast zablokować zasób**
```
env -u DISPLAY pagedjs-cli zdalny.html -o zdalny_zablokowany.pdf --blockRemote
```
(`zdalny.html` zawiera `<link rel="stylesheet" href="https://example.com/style.css">`.) Wynik próby:
**brak pliku wynikowego**, proces zakończył się niehandlowanym wyjątkiem `ProgressEvent:
ProgressEvent` z wnętrza Puppeteer (`Printer.render`) — nie czytelnym komunikatem „zasób
zablokowany”, tylko surowym crashem. **Nie zakładaj, że `--blockRemote` bezpiecznie „ominie” zasoby
zewnętrzne** — w praktyce bezpieczniejsze jest przygotowanie dokumentu **bez żadnych odwołań
zdalnych** (czcionki/style/obrazy skopiowane lokalnie do katalogu zadania) niż poleganie na tej
fladze jako siatce bezpieczeństwa.

**8. Pułapka potwierdzona testem — `--forceTransparentBackground` jest niesprawne w tej instalacji**
```
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega_transparent.pdf --forceTransparentBackground
```
Wynik próby: **brak pliku wynikowego**, błąd `TypeError: page._client.send is not a function`
wewnątrz `Printer.render` — niezgodność wersji API Puppeteer użytej przez tę konkretną funkcję
`pagedjs-cli` z faktycznie zainstalowaną wersją `puppeteer-core` (funkcja odwołuje się do
wewnętrznego pola `_client`, którego już nie ma w tej wersji biblioteki). **Traktuj tę flagę jako
niedziałającą na tym serwerze** — do przezroczystego tła ustaw jawnie `background: transparent` na
`html`/`body` w CSS zamiast polegać na fladze CLI (nie testowano tej alternatywy w tej sesji, ale to
standardowa właściwość CSS niezależna od błędu we fladze narzędzia).

**9. Zbyt krótki limit czasu — czytelny błąd, nie zawieszenie**
```
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega_timeout.pdf -t 1
```
Wynik próby: `TimeoutError: Navigation timeout of 1 ms exceeded`, kod wyjścia **1** — jawny,
łatwy do przechwycenia błąd zamiast zawieszenia procesu; dobra wiadomość przy projektowaniu
skryptu wsadowego z `--timeout` jako zabezpieczeniem przed nietypowo długim renderem.

**10. Emulacja mediów `screen` zamiast domyślnego `print`**
```
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega_screen.pdf --media screen
```
Wynik próby: **1,54 s**, plik **17 458 B** (minimalna różnica względem `print`, bo dokument testowy
nie ma osobnych reguł `@media screen`/`@media print`) — użyteczne, gdy CSS dokumentu ma świadomie
różne reguły dla obu trybów (np. ukrywanie elementów nawigacyjnych strony WWW tylko w druku, ale
dokument ma być wyeksportowany „jak wygląda na ekranie”).

**11. Test flagi `--blockLocal` — wynik niejednoznaczny na zasobie z tego samego katalogu**
```
env -u DISPLAY pagedjs-cli z_prawdziwym_obrazkiem.html -o z_obrazkiem_ok.pdf
env -u DISPLAY pagedjs-cli z_prawdziwym_obrazkiem.html -o z_obrazkiem_zablokowany.pdf --blockLocal
```
Wynik próby: **oba pliki identyczne, 6223 B** — dla obrazu odwołanego względną ścieżką w **tym
samym katalogu** co dokument HTML, `--blockLocal` nie dał obserwowalnej różnicy w tym teście. Nie
oznacza to, że flaga nic nie robi — prawdopodobnie blokuje dostęp poza katalogiem dokumentu/poza
jawnie dozwolonymi ścieżkami (`--allowedPath`), nie odwołania względne w tym samym katalogu; zawsze
zweryfikuj na docelowej strukturze katalogów zadania, zanim założysz, że flaga chroni przed
konkretnym scenariuszem (np. odwołaniem do plików spoza katalogu zadania).

**12. Diagnostyka wersji bez działającej flagi `--version`**
```
env -u DISPLAY pagedjs-cli --help
```
Wynik próby: pełna lista opcji (sekcja 4) — `--help` działa; `--version` **nie istnieje** w tym CLI
(`error: unknown option '--version'`), inaczej niż w większości narzędzi Node — wersję sprawdzaj w
rejestrze programów serwera albo w `package.json` pakietu, nie licz na `--version`.

**13. Dołożenie własnego skryptu przed renderem**
```
env -u DISPLAY pagedjs-cli ksiega.html -o ze_skryptem.html -x --additional-script znacznik.js
```
Wynik próby: **1,02 s**, w wynikowym HTML znacznik `<meta name="wygenerowano-przez-skrypt"
content="tak">` wstrzyknięty przez `znacznik.js` (nasłuch `DOMContentLoaded`) jest obecny —
potwierdzone `grep`. Mechanizm dokłada dowolny `<script>` do dokumentu **przed** uruchomieniem
silnika Paged.js — użyteczne do własnych handlerów Paged.js (np. niestandardowe liczniki, hooki
`before`/`after` z API Paged.js) bez modyfikowania źródłowego pliku HTML za każdym razem.

**14. Białe listy ścieżek zamiast pełnej blokady lokalnego dostępu**
```
env -u DISPLAY pagedjs-cli ksiega.html -o allowed.pdf --blockLocal --allowedPath "$(pwd)"
```
Wynik próby: **0,99 s**, plik **11 148 B** wygenerowany poprawnie mimo `--blockLocal` — bo katalog
roboczy został jawnie dopisany do `--allowedPath`. Bezpieczniejszy wzorzec niż poleganie na samym
`--blockLocal` (którego efekt w testach sekcji 5 był niejednoznaczny, przepis 11): **zablokuj
wszystko, potem jawnie dopuść tylko katalog zadania** — precyzyjna kontrola zamiast domyślnie
otwartego dostępu do całego systemu plików widocznego dla procesu Chromium.

## 5a. CSS do druku: co działa w pagedjs-cli – porównanie z vivliostyle (sprawdzone 01.10.2026)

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

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny**: do księgi znaku/raportu marki Nexus zawsze kontroluj rozmiar/orientację
  strony **wyłącznie przez CSS `@page`** (przepis 3) — flagi CLI do tego celu są w tej wersji albo
  nieaktywne (`--landscape`/`--page-size`), albo mają niepewną skalę (`--width`/`--height`, przepis
  4). Dołóż `--outline-tags` (przepis 2) do każdego dłuższego dokumentu — zakładki PDF to
  standardowy element profesjonalnego raportu/księgi, a koszt dodania jest zerowy.
- **Wydajność zmierzona**: 1,5–1,9 s na dokument kilkustronicowy, z czego większość to jednorazowy
  koszt startu Chromium (renderowanie samego układu Paged.js to dziesiątki milisekund — log narzędzia
  wprost to pokazuje). Dla wsadu wielu dokumentów rozważ jedno wywołanie na plik (Chromium startuje
  za każdym razem od nowa, `pagedjs-cli` nie ma trybu serwera wielokrotnego użytku jak `unoserver`).
- **Trzy potwierdzone, niedziałające/zawodne funkcje tej wersji (0.4.3)**: `--landscape` i
  `--page-size` (przepis 3, brak efektu), `--forceTransparentBackground` (przepis 8, crash),
  `--blockRemote` na dokumencie z realnym zasobem zdalnym (przepis 7, crash zamiast blokady). Nie
  trać czasu na debugowanie „dlaczego nie działa” — to potwierdzone ograniczenia zainstalowanej
  wersji, obejścia opisane przy każdym przepisie.
- **Pułapka: `--width`/`--height` dają nieoczekiwaną skalę** (przepis 4) — zawsze mierz wynik.
- **Pułapka: sieć zdalna w dokumencie wymaga proxy piaskownicy albo lepiej — unikaj jej całkowicie**
  (sekcja 3) — najbezpieczniejszy wzorzec to w pełni lokalny dokument (czcionki/obrazy skopiowane do
  katalogu zadania) niezależnie od `--blockRemote`.
- **Limit**: brak trybu serwera/demona — każde wywołanie to nowy proces Chromium od zera (w
  przeciwieństwie do `unoserver`, gdzie proces trwa między konwersjami); dla naprawdę dużej liczby
  dokumentów rozważ własny skrypt Puppeteer wielokrotnie używający jednej instancji przeglądarki,
  jeśli narzut startu (ok. 1,5 s/wywołanie) staje się realnym problemem czasowym.
- **Limit**: silnik to Chromium, nie prawdziwy silnik DTP — subtelności typograficzne najwyższej
  klasy (mikrotypografia, zaawansowane reguły łamania akapitów) są poza zasięgiem tego narzędzia.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch księgi znaku marki**: szablon HTML/CSS z tokenami marki (kolory z `python-brand-yml`/
`dembrandt`, skill `tokeny-projektowe`) → `pagedjs-cli --outline-tags "h1,h2"` (PDF z zakładkami) →
`pdfcpu validate` (bramka jakości) → `pdfcpu boxes add`/`gs -dPDFX` (jeśli księga idzie też do
druku, nie tylko dystrybucji cyfrowej).

**Łańcuch debugowania układu przed finalnym PDF**: `pagedjs-cli -x` (eksport HTML pośredniego,
przepis 6) → pobranie i podgląd w zwykłej przeglądarce → poprawki CSS → dopiero wtedy generowanie
finalnego PDF — oszczędza cykle pełnego renderu PDF przy iteracyjnym poprawianiu stylu.

**Weryfikacja wyniku bez GUI**:
- `pdfcpu info plik.pdf` — liczba stron i **rzeczywisty** rozmiar strony (obowiązkowe po użyciu
  `--width`/`--height`, przepis 4, i w ogóle po każdej zmianie CSS `@page`).
- `pdfcpu bookmarks export plik.pdf wynik.json` — potwierdzenie, że `--outline-tags` faktycznie
  wygenerował oczekiwaną, zagnieżdżoną strukturę zakładek (przepis 2).
- `pdftoppm -png -r 100 plik.pdf podglad` albo `mutool draw -o podglad-%d.png -r 100 plik.pdf` —
  wizualna kontrola numeracji stron/marginaliów/łamania rozdziałów bez otwierania w czytniku PDF.
- Kod wyjścia procesu (0 = sukces; przepisy 7–9 pokazują, że błędy Puppeteer/timeout kończą się
  niezerowym kodem) jako pierwsza, automatyczna bramka w skrypcie wsadowym.

Podsumowanie sprawności flag tej wersji (0.4.3), do szybkiej ściągawki przed pisaniem nowego
skryptu:

| Flaga | Działa w tej wersji | Zweryfikowano w przepisie |
|---|---|---|
| `--outline-tags` | tak, pełne zakładki PDF | 2 |
| `--style` | tak | 5 |
| `-x`/`--html` | tak | 6 |
| `-t`/`--timeout` | tak | 9 |
| `--media` | tak | 10 |
| `--additional-script` | tak | 13 |
| `--allowedPath` | tak | 14 |
| `--landscape` | **nie** — brak efektu | 3 |
| `--page-size` | **nie** — brak efektu | 3 |
| `--width`/`--height` | częściowo — zmienia wynik, ale ze złą skalą | 4 |
| `--blockLocal` | niejednoznaczne na ścieżkach względnych | 11 |
| `--blockRemote` | **nie** — crash zamiast blokady | 7 |
| `--forceTransparentBackground` | **nie** — crash | 8 |

## 8. Licencja

`pagedjs-cli` i biblioteka **Paged.js** (projekt Coko Foundation / PagedMedia): licencja **GNU
LGPL v3** — wolne oprogramowanie; użycie do generowania dokumentów PDF (nie modyfikacja i
redystrybucja samego silnika) nie rodzi obowiązków licencyjnych po stronie treści wynikowej.
Chromium (silnik renderujący): licencja **BSD** (projekt open source Google) — komercyjne użycie
bez ograniczeń. Wynikowe dokumenty PDF (księgi, raporty klienta) nie podlegają żadnej z tych
licencji — to produkt działania narzędzia, nie jego pochodna w rozumieniu prawa autorskiego.
