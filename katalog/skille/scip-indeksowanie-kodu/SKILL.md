---
name: scip-indeksowanie-kodu
description: "Paczka indekserów SCIP (SCIP Code Intelligence Protocol) — scip-go, scip-java, scip-python, scip-typescript, scip-clang budują precyzyjny indeks definicji/odwołań/typów dla swojego języka, a generyczne polecenie `scip` odczytuje, waliduje i przelicza statystyki dowolnego takiego indeksu. Sięgaj po tę paczkę, gdy trzeba zbudować dokładny graf ”co jest zdefiniowane gdzie i kto się do tego odwołuje” dla dużego repozytorium klienta (Go, Java, Python, TypeScript, C/C++) — jako dane wejściowe do własnego narzędzia analizy, do wyszukiwania semantycznego zamiast tekstowego, albo do zasilenia serwera code intelligence (Sourcegraph i podobne). To głębsza, precyzyjniejsza alternatywa dla `rg`/`ast-grep`, kosztem konieczności realnej kompilacji/rozwiązania zależności projektu."
license: Apache-2.0 dla wszystkich pięciu indekserów i generycznego CLI `scip` — bez ograniczeń użycia komercyjnego.
---

# scip-indeksowanie-kodu — indeksy SCIP dla Go, Javy, Pythona, TypeScriptu i C/C++

## 1. Do czego służy i kiedy sięgać

SCIP (SCIP Code Intelligence Protocol, następca LSIF) to format pliku binarnego (`.scip`, Protocol
Buffers) opisujący dla każdego pliku źródłowego: jakie symbole są w nim **zdefiniowane**, jakie
**odwołania** do innych symboli zawiera, oraz pełną **dokumentację/sygnaturę** każdego symbolu — z
rozwiązanymi typami, nie tylko dopasowaniem tekstowym. Pięć narzędzi w tej paczce buduje taki indeks
dla pięciu różnych języków (każde inaczej — Go i TypeScript przez własny, szybki parser; Python przez
Pyright pod spodem; Java przez realną kompilację Maven/Gradle; C/C++ przez Clang/LLVM z
`compile_commands.json`), a generyczne polecenie `scip` operuje na GOTOWYM pliku `.scip` niezależnie
od tego, który indekser go wyprodukował: statystyki, czytelny podgląd adnotowany, walidacja.

**Mocne strony:**
- Indeks jest **semantyczny**, nie tekstowy — "znajdź wszystkie odwołania do tej funkcji" nie da
  fałszywych trafień na identycznie nazwaną, ale inną funkcję w innym pliku/pakiecie.
- Format ujednolicony między językami — to samo narzędzie (`scip stats`/`scip print`) czyta indeks Go,
  Pythona czy TypeScriptu identycznie.
- Podstawa dla serwerów code intelligence (Sourcegraph i podobne) oraz własnych narzędzi agenta
  budujących mapę dużego, nieznanego repozytorium klienta przed refaktoryzacją.
- `scip snapshot` — czytelny, tekstowy podgląd indeksu z adnotacjami `^^^^ definition`/`reference`
  wprost pod kodem źródłowym — dobry sposób ręcznej weryfikacji, że indeksowanie faktycznie
  "rozumie" kod, a nie tylko go sparsowało powierzchownie.

**Kiedy NIE używać i czym zastąpić:**
- Szybkie wyszukiwanie tekstowe/wzorca w kodzie — `rg`/`ast-grep`, dużo szybsze i bez kosztu budowania
  pełnego indeksu.
- Przeglądanie kodu w edytorze na żywo (definicje, odwołania, podpowiedzi) — bezpośrednio serwery
  języka (`gopls`, `jdtls`, `pyright`, `typescript-language-server` — patrz skill `serwery-jezyka-lsp`
  dla części z nich) dają to samo bez pośredniego kroku budowania i przechowywania pliku indeksu.
- Graf zależności między MODUŁAMI (kto importuje kogo na poziomie pliku/pakietu, nie symbolu) —
  `madge`/`depcruise`/`pydeps`, prostsze i szybsze dla tego węższego pytania.
- Rust, Ruby, PHP i inne języki spoza tej piątki — brak indekserów SCIP dla nich na tym serwerze.

## 2. Uruchamianie na serwerze Danaco i warunki pracy agenta

```
scip --version
# scip version v0.10.0
```

Wszystkie sześć poleceń (`scip`, `scip-go`, `scip-java`, `scip-python`, `scip-typescript`,
`scip-clang`) są w `PATH` przez `/danaco-nexus/danaco-programs/bin/`. Agent Danaco uruchamia je przez
`run_program` w piaskownicy zadania — kod źródłowy klienta do zaindeksowania leży w katalogu
roboczym zadania. Cztery z pięciu indekserów (Go, Python, TypeScript, C/C++) pracują **w pełni
lokalnie i szybko** (dziesiąte części sekundy w testach niżej) bez potrzeby sieci. **`scip-java` jest
wyjątkiem: uruchamia prawdziwy Maven/Gradle, który POBIERA zależności projektu z sieci** — przez
pośrednika `127.0.0.1:3128` na portach 80/443 w piaskownicy (repozytorium Maven Central jest pod
HTTPS, więc mieści się w dozwolonym zakresie).

**Repozytorium lokalne Maven dla `scip-java`.** Stan 02.10.2026: wspólne `/danaco-nexus/danaco-cache/maven`
(`admin:programy-zapis 2775` + ACL grupy) przyjmuje zapis kont `admin` i `agent` — `scip-java index`
na projekcie Maven bez własnego `MAVEN_OPTS` kończy się `BUILD SUCCESS`, kod 0 na obu kontach.
Nakładka `scip-java` nie wczytuje pomocnika `bin/.zapis-konta.sh`, więc w piaskownicy Nexusa
(`/danaco-nexus/danaco-cache` tylko do odczytu) i dla izolacji zadania klienta nadal wskazuj prywatne repozytorium
(prywatne + wspólne jako ogon tylko do odczytu, Maven ≥ 3.9):
```bash
export MAVEN_OPTS="-Dmaven.repo.local=$PWD/.m2repo -Dmaven.repo.local.tail=/danaco-nexus/danaco-cache/maven"
scip-java index --output index.scip
```
Bez tego pierwsze uruchomienie na projekcie Maven **zawiedzie natychmiast** przy próbie zapisu do
współdzielonego cache (przepis 4.10). Program pracuje bez okna, wyłącznie na CPU.

## 3. Przegląd poleceń istotnych w praktyce

| Polecenie | Do czego | Wymaga |
|---|---|---|
| `scip-go` | indeksuje moduł Go w bieżącym katalogu → `index.scip` | `go.mod` |
| `scip-python index . --output PLIK` | indeksuje pakiet Python (przez Pyright) | `pyproject.toml`/pliki `.py` |
| `scip-typescript index --output PLIK` | indeksuje projekt TypeScript/JavaScript | `tsconfig.json` |
| `scip-java index --output PLIK` | indeksuje projekt Maven (realna kompilacja) | `pom.xml`, sieć do zależności |
| `scip-clang --compdb-path=PLIK` | indeksuje C/C++ wg bazy poleceń kompilacji | `compile_commands.json` |
| `scip stats --from PLIK.scip` | statystyki: liczba dokumentów, definicji, odwołań, rozmiary | istniejący indeks |
| `scip snapshot --from PLIK.scip --to KATALOG` | czytelny, adnotowany podgląd tekstowy indeksu | istniejący indeks |
| `scip print PLIK.scip` | pełny zrzut struktury indeksu (debug, bardzo szczegółowy) | istniejący indeks |
| `scip lint PLIK.scip` | flaguje potencjalne problemy w samym indeksie | istniejący indeks |

## 4. Przepisy krok po kroku (przetestowane na serwerze Danaco)

Próby w `~/tmp/skille-proby/scip-indeksowanie-kodu/`, `scip v0.10.0`.

### 4.1 Wersja i pomoc narzędzia generycznego
```
scip --version
scip --help
```
**Wynik próby:** `v0.10.0`, potwierdzona pełna lista podkomend (`lint`, `print`, `snapshot`, `stats`,
`test`, `expt-convert`) — tabela w sekcji 3.

### 4.2 Indeksowanie projektu Go
```bash
# go.mod + main.go z funkcja Dodaj()
scip-go
```
**Wynik próby:** 0,25 s, log postępu (`Resolving module name`, `Loading Packages`, `Indexing
Implementations [16/16]`), plik `index.scip` **907 B**. Zero konfiguracji ponad standardowy `go.mod`.

### 4.3 Indeksowanie pakietu Python
```bash
scip-python index . --output index.scip
```
**Wynik próby:** 0,40 s, `index.scip` **828 B**. Log ostrzega o setkach pakietów systemowych bez
informacji o wersji (`Could not find package information for: ...`) — nieszkodliwe, dotyczy
środowiska Pythona serwera, nie samego indeksowanego kodu; indeksowanie mimo to kończy się sukcesem
(`Sucessfully wrote SCIP index to index.scip`).

### 4.4 Indeksowanie projektu TypeScript
```bash
scip-typescript index --output index.scip
```
**Wynik próby:** 0,22 s, `index.scip` **796 B** — najszybszy z czterech lekkich indekserów w tym
teście.

### 4.5 Indeksowanie C/C++ przez bazę poleceń kompilacji
```bash
scip-clang --compdb-path=compile_commands.json
```
**Wynik próby:** 0,1 s, log `Indexed main.cpp` → `Merged partial index` → `Finished indexing 1
translation units`, `index.scip` **626 B**. Wymaga wyłącznie poprawnego `compile_commands.json`
(format generowany automatycznie przez CMake z `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`, tu przygotowany
ręcznie dla minimalnego przykładu jednego pliku).

### 4.6 Indeksowanie projektu Java (Maven) — z poprawką repozytorium lokalnego
```bash
export MAVEN_OPTS="-Dmaven.repo.local=$PWD/.m2repo"
scip-java index --output index.scip
```
**Wynik próby:** **12,4 s** (pobranie zależności Mavena — `maven-archiver`, `plexus-archiver` i inne —
z Maven Central przy pierwszym uruchomieniu), `BUILD SUCCESS`, `index.scip` **1805 B**. Zdecydowanie
najwolniejszy z pięciu indekserów (jedyny wymagający prawdziwej kompilacji + rozwiązania zależności),
ale w pełni działający po zastosowaniu poprawki z sekcji 2.

### 4.7 Statystyki gotowego indeksu
```
scip stats --from projgo/index.scip
```
**Wynik próby:** natychmiastowe, pełny JSON: `"documents": 1`, `"occurrences": 11`,
`"definitions": 5`, rozkład percentylowy rozmiaru dokumentów w bajtach. Gotowy materiał liczbowy do
raportu "jak duży/złożony jest ten indeks" bez ręcznego liczenia.

### 4.8 Czytelny, adnotowany podgląd indeksu
```
scip snapshot --from projgo/index.scip --to projgo-snapshot --strict=false
```
**Wynik próby:** natychmiastowe, katalog `projgo-snapshot/main.go` z oryginalnym kodem źródłowym
przeplecionym adnotacjami:
```
  import "fmt"
//        ^^^ reference scip-go gomod github.com/golang/go/src go1.22 fmt/
  func Dodaj(a, b int) int {
//     ^^^^^ definition scip-go gomod nexusdemo . nexusdemo/Dodaj().
//           kind Function
```
**Potwierdzona pułapka:** bez `--strict=false` polecenie kończy się błędem
`main.go: use --strict=false to ignore this error` przy najmniejszej niezgodności (np. indeks
zbudowany na nieco innej wersji pliku niż ta obecnie na dysku) — dla samej inspekcji wizualnej zawsze
dodawaj tę flagę; zostaw domyślny tryb ścisły tylko do automatycznych testów regresji indeksera.

### 4.9 Pełny zrzut struktury (debug)
```
scip print projgo/index.scip
```
**Wynik próby:** pełna, bardzo szczegółowa struktura (`scip.Index` → `Metadata` → `Documents` →
`Occurrences` z zakresami, symbolami, rolami) w kolorowanym formacie Go — przydatne przy debugowaniu
samego procesu indeksowania (np. "dlaczego ten symbol nie ma dokumentacji"), nie do codziennej pracy.

### 4.10 Pułapka (stan do 01.10.2026): domyślne repozytorium Maven niezapisywalne
```
scip-java index --output index.scip     # BEZ MAVEN_OPTS
```
**Wynik próby 01.10.2026:** `BUILD FAILURE`, `java.nio.file.AccessDeniedException: /danaco-nexus/danaco-cache/maven/org`.
**02.10.2026:** na kontach `admin` i `agent` to samo polecenie — `BUILD SUCCESS` (repozytorium
zapisywalne dla grupy). Ten objaw zobaczysz dziś w piaskownicy Nexusa albo na koncie spoza grupy
`programy-zapis` — wtedy własne `-Dmaven.repo.local` (przepis 4.6).

### 4.11 Poprawna składnia `scip stats`/`scip snapshot` — pułapka argumentu pozycyjnego
Pierwsza, intuicyjna próba `scip stats index.scip` (ścieżka jako argument pozycyjny) **nie działa** —
generyczne polecenie `scip` wymaga jawnej flagi `--from`:
```
scip stats --from index.scip           # POPRAWNIE
scip stats index.scip                  # BŁĄD: "no such file or directory: index.scip" (szuka domyslnej nazwy, ignoruje argument)
```
Analogicznie `scip snapshot` wymaga `--from PLIK.scip --to KATALOG_WYNIKOWY` — parametr `--from` to
zawsze ISTNIEJĄCY plik `.scip`, nigdy katalog źródłowy (łatwa pomyłka, bo indeksery języka biorą
katalog/projekt, a generyczne `scip` bierze już gotowy plik indeksu).

### 4.12 `scip-go` — wersja i pomoc dedykowane indekserowi Go
```bash
scip-go --version
scip-go --help
```
**Wynik próby:** **0.2.7**; pomoc: `Usage: scip-go <command> [flags]` w stylu Go CLI (`-h, --help`,
`-v, --version`) — wersja NIEZALEŻNA od generycznego `scip` (przepis 4.1, `v0.10.0`), osobny projekt
open source o własnym cyklu wydań, mimo że wywoływany bezpośrednio przez `scip-go` w przepisie 4.2.

### 4.13 `scip-python` — wersja i pomoc dedykowane indekserowi Python
```bash
scip-python --version
scip-python --help
```
**Wynik próby:** **0.6.6**; pomoc w stylu `commander` (Node.js): `Usage: scip-python [options]
[command]`, `-V, --version`, `-h, --help` — format pomocy WYRAŹNIE inny niż `scip-go` (styl Go
zamiast stylu bibliotek npm), mimo wspólnej przynależności obu do tego samego ekosystemu Sourcegraph.

### 4.14 `scip-typescript` — wersja i pomoc dedykowane indekserowi TS/JS
```bash
scip-typescript --version
scip-typescript --help
```
**Wynik próby:** **0.4.0**; pomoc wskazuje pełną dokumentację zewnętrzną (`For usage examples, see
https://github.com/sourcegraph/scip-typescript/...`) — jedyny z pięciu indekserów z jawnym
odesłaniem do README zamiast pełnego opisu flag wprost w `--help`, warto sprawdzić README przy
nietypowych przypadkach (monorepo, projekty z niestandardową konfiguracją `tsconfig.json`).

### 4.15 `scip-java` — wersja i pomoc dedykowane indekserowi Java/Kotlin
```bash
scip-java --version
scip-java --help
```
**Wynik próby:** `scip-java version 0.0.0-SNAPSHOT` — kompilowany z gałęzi rozwojowej, NIE z
oznaczonego wydania (inaczej niż pozostałe cztery indeksery z realnymi numerami wersji) — istotne przy
zgłaszaniu błędu twórcom: nie ma stabilnego numeru wydania do przywołania, tylko commit źródłowy.

### 4.16 `scip-clang` — wersja i pomoc dedykowane indekserowi C/C++
```bash
scip-clang --version
scip-clang --help
```
**Wynik próby:** `scip-clang 0.4.0`, **Based on Clang/LLVM 2078da43e25a4623cab2d0d60decddf709aaea28**
— jedyny indekser wypisujący konkretny commit LLVM źródłowy (nie tylko numer wydania) obok własnej
wersji — istotne przy diagnozowaniu rozbieżności w wyniku indeksowania między środowiskami, gdzie
inna wersja bazowego LLVM może inaczej parsować niektóre konstrukcje C++ nowoczesnego standardu.

## 5. Jakość, wydajność, limity, pułapki

- **`scip-java` w piaskownicy wymaga własnego `MAVEN_OPTS`** (przepisy 4.6, 4.10) — najczęstsza, blokująca pułapka
  tej paczki w piaskownicy.
- **`scip snapshot` domyślnie w trybie ścisłym** (przepis 4.8) — dodawaj `--strict=false` do zwykłej
  inspekcji.
- **Generyczne `scip` zawsze przez `--from`, nigdy argumentem pozycyjnym** (przepis 4.11).
- **Wydajność bardzo zróżnicowana między językami:** Go/Python/TypeScript/C++ to ułamki sekundy na
  małym projekcie; Java to rząd kilkunastu sekund NAWET na malutkim projekcie (koszt uruchomienia
  Mavena i pobrania podstawowych zależności) — na dużym, realnym repozytorium klienta różnica będzie
  jeszcze wyraźniejsza.
- **`scip-python` generuje dużo szumu ostrzeżeń** o pakietach systemowych bez metadanych wersji
  (przepis 4.3) — nie oznacza to błędu indeksowania, sprawdzaj końcowy komunikat sukcesu i sam plik
  wynikowy, nie samą obecność ostrzeżeń w logu.
- **Limit:** żaden z indekserów nie naprawia/nie modyfikuje kodu źródłowego — to narzędzia WYŁĄCZNIE
  do analizy/budowy indeksu, read-only względem kodu klienta.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`jq`** na wyniku `scip stats` (JSON) do wyciągnięcia konkretnych metryk do raportu zbiorczego
  wielu modułów/repozytoriów klienta.
- **Serwery języka** (`gopls`, `jdtls`, `pyright`/`basedpyright`, `typescript-language-server`) — dają
  code intelligence NA ŻYWO w edytorze bez pośredniego pliku `.scip`; SCIP ma sens, gdy indeks ma być
  **przechowywany/współdzielony** (np. zasilenie Sourcegraph) albo przetwarzany PROGRAMOWO przez
  własne narzędzie agenta, nie do jednorazowego "znajdź definicję".
- **`repomix`** — po zbudowaniu indeksu SCIP, `scip snapshot` (przepis 4.8) daje tekstowy materiał z
  adnotacjami symboli, który można dorzucić jako kontekst do dalszej analizy przez model, obok
  surowego kodu spakowanego przez `repomix`.
- **Weryfikacja wyniku:** rozmiar pliku `.scip` >0 jako podstawowa bramka, `scip stats --from` z
  `"documents"` zgodnym z oczekiwaną liczbą plików projektu, `scip lint` do wykrycia wewnętrznych
  niespójności samego indeksu przed dalszym przetwarzaniem.

## 6a. Zweryfikowany przykład: indeks Go i jego odczyt

Sprawdzone na serwerze (scip v0.10.0, scip-go 0.2.7):
```bash
export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp; cd "$TMPDIR/m"   # katalog z go.mod + main.go
scip-go index                    # -> index.scip (863 B na mini-module), "Visiting/Indexing" postęp
scip stats index.scip            # -> {"documents": 1, "documentSizes": {...percentyle...}}
scip print index.scip | head     # -> struktura Index/Metadata/ToolInfo{Name:"scip-go"} ...
```
Zweryfikowano cały cykl: `scip-go index` w katalogu z `go.mod` zbudował `index.scip`, a generyczne
`scip stats`/`print` odczytały go (statystyki + czytelna struktura Protobuf). `scip stats` może wypisać
ostrzeżenie „Couldn't count lines of code", gdy uruchomione bez dostępu do plików źródłowych — jest
nieszkodliwe dla samych statystyk indeksu. Ten sam `scip` przeczyta identycznie indeks z dowolnego
innego indeksera (Python, TypeScript, Java, C/C++) — to sedno ujednolicenia SCIP: jeden format, jedno
narzędzie odczytu, wiele języków. Do ręcznej kontroli „czy indeks rozumie kod" użyj `scip snapshot`,
który wypisuje adnotacje `definition`/`reference` wprost pod liniami źródła.

## 6b. Użycie indeksu: „gdzie zdefiniowane, kto używa” – i czego indeks nie widzi (02.10.2026)

**Zbudowanie i zapytanie** (pakiet `email` z biblioteki standardowej, 29 plików):
```bash
scip-python index . --project-name email-test --project-version 1     # 3,8 s → index.scip 1,3 MB
scip print --json index.scip > index.json                               # format stabilny (tekstowy wydruk może się zmieniać)
python3 references/scip_szukaj.py index.json "Message#get_payload()."  # definicje i odwołania z plik:linia
python3 references/scip_szukaj.py index.json "parseaddr" --zawiera     # wszystkie symbole z fragmentem (też parametry)
```
Identyfikator symbolu SCIP: `schemat menedżer pakiet wersja ścieżka/Nazwa`, gdzie końcówka mówi, czym
jest symbol: `Klasa#`, `Klasa#metoda().`, `funkcja().`, `funkcja().(parametr)`, `modul/zmienna.`;
rola `symbol_roles & 1` = definicja, reszta = odwołania. Zmienne lokalne mają symbole `local N` (skrypt
je pomija).

**Wynik i interpretacja:**

| Pytanie | SCIP (scip-python) | `rg -nw` |
|---|---|---|
| `Message#get_payload()` – odwołania | **2** (`message.py:1088`, `:1135` – wywołania na `self`) | 22 wiersze (bez definicji) |
| `email.utils.parseaddr()` – odwołania w pakiecie | 0 (funkcja używana tylko poza pakietem) | 3 (definicja i wzmianki) |

SCIP pokazuje tylko odwołania, które **rozwiązał typami**. W Pythonie `msg.get_payload()` na parametrze
bez adnotacji (`encoders.py`, `generator.py`, `contentmanager.py`, `iterators.py` – kilkanaście wywołań) nie jest
powiązane z `Message#get_payload` – indeks ich nie zgłosi. Za to nie myli metod o tej samej nazwie
w różnych klasach i nie liczy komentarzy (dwa trafienia `rg` to docstringi). Zasady:
- w językach statycznie typowanych (Go, Java, TypeScript ze ścisłymi typami, C/C++ z bazą kompilacji)
  lista odwołań z SCIP jest praktycznie kompletna – można na niej opierać refaktoryzację;
- w Pythonie i JS bez typów traktuj SCIP jako **dolną granicę** – uzupełnij `ast-grep`
  (`$O.get_payload($$$)`, skill `przeszukiwanie-kodu-zrodlowego`) i przejrzyj ręcznie; dodanie adnotacji
  typów parametrów od razu zwiększa kompletność indeksu;
- przed zmianą publicznego API sprawdź też użycia **poza** repozytorium (inne projekty klienta) –
  indeks obejmuje tylko zindeksowany kod.

**Kontrola, że indeks „rozumie” plik:** `scip snapshot` wypisuje adnotacje `definition`/`reference`
pod liniami źródła – gdy przy wywołaniu brak adnotacji, typ odbiorcy jest nieznany.

## 7. Pliki tymczasowe i cache

- **Indeks `.scip` i wynik `scip print`/`snapshot` do `$TMPDIR`** = `/danaco-nexus/danaco-cache/konta/admin/tmp`
  albo do katalogu projektu; NIGDY do `~` (0750). Indeks dużego repozytorium bywa duży — sprzątaj
  (dysk 91–92%).
- **Każdy indekser wymaga TOOLCHAINU swojego języka i realnego rozwiązania zależności** (to cena
  precyzji): `scip-go` — `go.mod` + toolchain Go; `scip-typescript` — `tsconfig` (albo `--infer-tsconfig`);
  `scip-python` — Pyright pod spodem; `scip-clang` — `compile_commands.json` (z `cmake
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON`); `scip-java` — realna kompilacja Maven/Gradle/sbt z wtyczką
  semanticdb.
- **`scip-java` przy PIERWSZYM użyciu POBIERA wtyczkę z sieci** — w środowisku odciętym pierwsze
  indeksowanie Javy się nie powiedzie; uruchom raz z dostępem do sieci (przez pośrednika), by wtyczka
  trafiła do pamięci podręcznej, albo przygotuj ją wcześniej.
- **Kompilacja/indeksowanie dużego repo obciąża CPU i dysk** — `nice`/`ionice` dla dużych projektów;
  buduj w `$TMPDIR`/projekcie, nie w katalogach programów.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `scip-java` pada przy pierwszym użyciu | pobiera wtyczkę semanticdb z sieci, a jej brak | uruchom raz z dostępem do sieci (pośrednik) / przygotuj wtyczkę; potem działa offline |
| `scip-go` nie indeksuje / pusty indeks | brak `go.mod` albo błąd kompilacji modułu | uruchom w katalogu z `go.mod`; napraw kompilację (indekser wymaga poprawnego builda) |
| `scip-clang` „no compile commands" | brak `compile_commands.json` | `cmake -S . -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON`; `--compdb-path=build/...` |
| `scip-typescript` nie znajduje konfiguracji | brak `tsconfig.json` | `--infer-tsconfig` albo wskaż `tsconfig` (uwaga: globalny TS7 — patrz skill typescript-language-server) |
| `scip stats`: „Couldn't count lines of code" | brak dostępu do plików źródłowych z katalogu uruchomienia | nieszkodliwe dla statystyk indeksu; uruchom z katalogu repozytorium |
| indeks nieaktualny po zmianie kodu | `.scip` to migawka, nie żywy widok | przebuduj indeks po zmianach (jak build); do żywej nawigacji użyj LSP |
| wolne indeksowanie dużego repo | realna kompilacja/rozwiązanie zależności | to koszt precyzji; `nice`/`ionice`; do szybkiego szukania `rg`/`ast-grep` |
| `Permission denied` przy zapisie | zapis do `~` (0750) | indeks/wynik do `$TMPDIR`/projektu |

## 9. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`; indeks `.scip` tam/w projekcie, nie w `~`.
2. Właściwy indekser dla języka: go/typescript/python/java/clang; każdy wymaga swojego toolchainu.
3. `scip-go` w katalogu z `go.mod`; `scip-clang` z `compile_commands.json`; `scip-typescript` z tsconfig/`--infer-tsconfig`.
4. `scip-java` — pierwsze użycie wymaga sieci (pobiera wtyczkę); potem offline.
5. Generyczne `scip stats`/`print`/`snapshot` działa na dowolnym `.scip` niezależnie od indeksera.
6. Indeks to MIGAWKA — przebuduj po zmianach kodu (jak build).
7. Szybkie szukanie tekstowe → `rg`/`ast-grep`; żywa nawigacja w edytorze → LSP; SCIP do precyzyjnego,
   trwałego grafu definicji/odwołań.
8. Duże repo: `nice`/`ionice`; buduj w `$TMPDIR`/projekcie.
9. Weryfikacja: `scip stats` (documents, symbole), `scip snapshot` (adnotacje def/ref pod kodem).
10. Zasilenie Sourcegraph/własnego narzędzia — `.scip` jako wejście.

## 10. Ścieżka nauki

1. **Czym jest SCIP.** Format `.scip` (Protobuf): definicje, odwołania, typy — semantyczny, nie tekstowy.
   Zbuduj mały indeks (`scip-go index`) i obejrzyj `scip stats`/`print` (zweryfikowane).
2. **Indekser per język.** Który do czego i czego wymaga (toolchain, konfiguracja); `scip-go`/
   `scip-typescript` szybkie, `scip-java` z kompilacją (i siecią przy pierwszym użyciu).
3. **Generyczne `scip`.** `stats`/`print`/`snapshot`/`convert` na gotowym `.scip` niezależnie od języka.
4. **Weryfikacja rozumienia.** `scip snapshot` — adnotacje def/ref pod kodem pokazują, czy indeks
   faktycznie „rozumie" kod.
5. **Koszt vs precyzja.** Sekcja 7: SCIP wymaga realnej kompilacji/zależności — droższy niż `rg`, ale
   bez fałszywych trafień. Kiedy warto.
6. **Aktualność.** Indeks to migawka — przebudowa po zmianach; do żywej nawigacji LSP.
7. **Integracja.** Sourcegraph/własne narzędzia analizy dużego repo; komplementarny do LSP
   (typescript-language-server) i `rg`/`ast-grep`.

## 11. Licencja

Wszystkie pięć indekserów (`scip-go`, `scip-java`, `scip-python`, `scip-typescript`, `scip-clang`)
oraz generyczne CLI `scip` są na licencji **Apache License 2.0** — bez ograniczeń użycia
komercyjnego. `scip-clang` dodatkowo korzysta z komponentów LLVM/Clang (licencja Apache-2.0 z
wyjątkami LLVM, również permisywna).
