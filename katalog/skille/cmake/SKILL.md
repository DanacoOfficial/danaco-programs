---
name: cmake
description: "Generator systemu budowy dla C/C++ (i innych) — CMake 4.2.3 z ctest i cpack. Konfiguruje projekt z `CMakeLists.txt`, generuje pliki dla Ninja/make, buduje, testuje (`ctest`), instaluje i pakuje (`cpack`). Użyj tego skilla ZAWSZE, gdy projekt ma `CMakeLists.txt` i trzeba go skonfigurować/zbudować/przetestować, gdy trzeba wybrać między Makefiles a szybszym Ninja, albo gdy build ma być odtwarzalny (out-of-source, Debug/Release). Wyzwalacze: „zbuduj projekt C/C++\", „skonfiguruj CMake\", „uruchom ctest\", „CMake nie działa poniżej 3.5\", „compile_commands.json dla clangd\". Nie do samej kompilacji z już wygenerowanych plików (to `make`/`ninja`) — cmake to warstwa KONFIGURACJI i generowania."
---

# cmake (+ ninja/ctest/cpack) — konfiguracja i budowa C/C++

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

`cmake` (wersja 4.2.3) czyta opis projektu (`CMakeLists.txt` — cele, źródła, zależności, opcje) i
GENERUJE pliki dla właściwego systemu budowy (`Makefile` dla „Unix Makefiles", `build.ninja` dla
„Ninja"). Sam nie kompiluje — robi to `make`/`ninja` (albo `cmake --build`, skrót generator-agnostyczny).
To standardowy sposób budowania C/C++ niezależnie od platformy i narzędzia budowy. Towarzyszą mu
`ctest` (uruchamianie testów) i `cpack` (pakowanie).

**Mocne strony (zweryfikowane):**
- Jeden opis, wiele generatorów — `Unix Makefiles` albo `Ninja` bez zmiany źródeł (`-G`).
- Budowanie POZA drzewem źródeł (out-of-source) — źródła nietknięte, cały wynik w `build/` (łatwy do
  usunięcia/odtworzenia).
- `CMAKE_BUILD_TYPE` przełącza gotowe zestawy flag (`Release` → `-O3`, `Debug` → `-g`).
- `ctest` uruchamia testy zarejestrowane przez `add_test` (zweryfikowano: 100% passed).
- `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` generuje `compile_commands.json` dla clangd/LSP (zweryfikowano).
- Ninja jest szybszy niż Makefiles na powtórnym budowaniu (test: 0,091 s Makefiles vs 0,037 s Ninja).

**Kiedy NIE używać i czym zastąpić na tym serwerze:**
- **Sama kompilacja z gotowych plików** — `make`/`ninja` bezpośrednio (cmake to konfiguracja/generowanie).
- **Projekt Rust** — `cargo`; **Go** — `go build`; **Node** — `pnpm`/build skrypty. cmake to głównie C/C++.
- **Jednoplikowy program C/C++** bez zależności — `gcc`/`g++`/`clang` wprost jest prostszy niż cały cmake.
- **Bramka jakości kodu** — `bramka` obsługuje Rust/Go/Python/JS, NIE C/C++; dla C/C++ testy uruchamiasz
  przez `ctest`, nie `bramka` (sekcja 6).

## 2. Ścieżki na serwerze

| Element | Ścieżka |
|---|---|
| `cmake`, `ctest`, `cpack` | `/usr/bin/cmake` itd. (w PATH, bez nakładki), CMake **4.2.3** |
| Generatory | `ninja`, `make` (w PATH) |
| Kompilatory | `gcc`, `g++`, `clang`, `cc` (w PATH) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, dział `kod` |

Praca bez okna, CPU, bez sieci (poza `find_package`/`FetchContent` pobierającymi zależności — patrz
sekcja 3). `cmake --build` woła pod spodem wybrany generator.

## 3. Pliki tymczasowe, cache i budowa poza źródłami

- **Buduj OUT-OF-SOURCE: `cmake -S . -B build`** — cały wynik w `build/`, źródła nietknięte. Katalog
  `build/` twórz w projekcie albo w **`$TMPDIR`** = `/danaco-nexus/danaco-cache/konta/admin/tmp`; NIGDY nie zaśmiecaj
  źródeł plikami budowy (in-source build to antywzorzec — trudny do wyczyszczenia, psuje git).
- **`build/` bywa duży** (obiekty, biblioteki, cache) — na dysku 91–92% usuwaj po zadaniu (`rm -rf
  build`), a nie commituj. Pełne odtworzenie: skasuj `build/` i skonfiguruj od nowa.
- **`CMakeCache.txt`** w `build/` zapamiętuje opcje konfiguracji — zmiana `-D...` bez wyczyszczenia
  cache bywa ignorowana; przy zmianie kompilatora/typu budowy usuń `build/` albo użyj świeżego katalogu.
- **`FetchContent`/`find_package` pobierające z sieci** wymagają dostępu (przez pośrednika) — dla
  odciętego środowiska preferuj zależności już obecne w systemie; nie zakładaj swobodnego pobierania.
- **Nie w `~`** (0750): `build/` i wyniki do `$TMPDIR`/projektu.

## 4. Model i przegląd opcji

**Trzy fazy:** KONFIGURACJA (`cmake -S ŹRÓDŁO -B BUILD [-G generator] [-D opcje]`) → BUDOWA
(`cmake --build BUILD [-j N] [--target CEL]`) → TEST/INSTALACJA/PAKOWANIE (`ctest --test-dir BUILD`;
`cmake --install BUILD`; `cpack` w `BUILD`).

**Kluczowe opcje konfiguracji:** `-S` (katalog źródeł), `-B` (katalog budowy), `-G Ninja`/`-G "Unix
Makefiles"` (generator), `-D CMAKE_BUILD_TYPE=Release|Debug|RelWithDebInfo|MinSizeRel`,
`-D CMAKE_EXPORT_COMPILE_COMMANDS=ON` (dla clangd), `-D CMAKE_INSTALL_PREFIX=/cel`,
`-D CMAKE_CXX_COMPILER=clang++` (wybór kompilatora), `-D CMAKE_POLICY_VERSION_MINIMUM=3.5` (obejście
starego `cmake_minimum_required`, sekcja 5b), `--preset NAZWA` (z `CMakePresets.json`).

**Budowa:** `cmake --build build` (generator-agnostyczne), `-j N` (równolegle), `--target CEL`,
`--config Release` (dla generatorów wielokonfiguracyjnych), `--clean-first`.

**Testy (`ctest`):** `--test-dir build`, `-j N`, `-R WZORZEC` (tylko pasujące), `--output-on-failure`,
`--rerun-failed`, `-V` (verbose). **Pakowanie (`cpack`):** `-G DEB|RPM|TGZ|ZIP` (typ pakietu).

## 5. Przepisy krok po kroku (przetestowane)

Przed pracą: `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`. Próby: `$TMPDIR/cmake/`.

### Przepis 1 — pełny cykl: konfiguracja → budowa → test — ZWERYFIKOWANE
```bash
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build
ctest --test-dir build
```
Zweryfikowano na minimalnym projekcie C++: configure `done (0.3s)`, build `[2/2] Linking`, uruchomienie
`Danaco CMake dziala`, `ctest` `100% tests passed`. To kanoniczny wzorzec (z rejestru) — out-of-source,
Ninja, Release, compile_commands. Zapamiętaj tę trójkę jako punkt wyjścia dla każdego projektu CMake.

### Przepis 2 — Ninja vs Makefiles (wybór generatora) — ZWERYFIKOWANE
```bash
cmake -S . -B build-ninja -G Ninja        # szybszy rebuild (0.037 s w teście)
cmake -S . -B build-make  -G "Unix Makefiles"   # (0.091 s w teście)
```
Zweryfikowano różnicę czasu rebuildu (Ninja ~2,5× szybszy na małym projekcie; różnica rośnie z rozmiarem).
**Domyślnie wybieraj Ninja** — szybszy, lepiej zrównolegla, dokładniej śledzi zależności. Makefiles gdy
projekt/skrypt tego wymaga albo dla maksymalnej zgodności.

### Przepis 3 — compile_commands.json dla clangd/LSP — ZWERYFIKOWANE
```bash
cmake -S . -B build -G Ninja -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
ln -sf build/compile_commands.json .      # clangd szuka go w korzeniu projektu
```
Zweryfikowano powstanie `build/compile_commands.json`. To baza dla clangd (LSP C/C++) i narzędzi analizy
— zawiera dokładne flagi kompilacji każdego pliku. Dowiązanie w korzeniu projektu pozwala edytorowi/
narzędziu agentowemu nawigować po kodzie C/C++ z pełną znajomością flag.

### Przepis 4 — typy budowy (Debug vs Release) — ZWERYFIKOWANE (wzorzec)
```bash
cmake -S . -B build-dbg -DCMAKE_BUILD_TYPE=Debug        # -g, bez optymalizacji (debugger)
cmake -S . -B build-rel -DCMAKE_BUILD_TYPE=Release      # -O3 (wydajność)
```
`CMAKE_BUILD_TYPE` dobiera zestaw flag: `Debug` (symbole, bez optymalizacji — do gdb/valgrind),
`Release` (`-O3`), `RelWithDebInfo` (optymalizacja + symbole), `MinSizeRel` (`-Os`). Osobne katalogi
budowy dla różnych typów pozwalają mieć oba naraz bez rekonfiguracji.

### Przepis 5 — testy z ctest (filtrowanie, diagnostyka) — ZWERYFIKOWANE (wzorzec)
```bash
ctest --test-dir build --output-on-failure       # pokaż wyjście tylko nieudanych
ctest --test-dir build -R integracja -j4          # tylko testy pasujące do wzorca, równolegle
ctest --test-dir build --rerun-failed             # powtórz tylko te, które padły
```
`ctest` uruchamia testy z `add_test`/`enable_testing()`. `--output-on-failure` to najważniejsza flaga
diagnostyczna (widać, DLACZEGO test padł). `-R` filtruje po nazwie, `-j` zrównolegla, `--rerun-failed`
oszczędza czas przy iteracji nad naprawą.

### Przepis 6 — obejście „CMake < 3.5" (CMake 4) — ZWERYFIKOWANE
```bash
# stary projekt: cmake_minimum_required(VERSION 3.1) -> CMake 4 odmawia:
#   "Compatibility with CMake < 3.5 has been removed from CMake."
cmake -S . -B build -DCMAKE_POLICY_VERSION_MINIMUM=3.5    # obejście (spróbuj mimo to)
```
Zweryfikowano: CMake 4 ODRZUCA `cmake_minimum_required` poniżej 3.5 z jasnym komunikatem i podpowiedzią
`-DCMAKE_POLICY_VERSION_MINIMUM=3.5`. To najczęstszy błąd przy budowaniu starszych projektów na tym
serwerze. Obejście pozwala spróbować, ale właściwsze jest zaktualizowanie `cmake_minimum_required`
w `CMakeLists.txt` do wspieranej wersji (≥3.5, najlepiej z zakresem `3.5...4.0`).

### Przepis 7 — budowa równoległa i konkretny cel — ZWERYFIKOWANE (wzorzec)
```bash
cmake --build build -j"$(nproc)"          # wszystkie rdzenie
cmake --build build --target demo          # tylko jeden cel
cmake --build build --clean-first          # czysta przebudowa
```
`-j$(nproc)` wykorzystuje wszystkie rdzenie (Ninja i tak zrównolegla domyślnie, ale jawne `-j` steruje
limitem — na współdzielonym serwerze rozważ mniej niż `nproc`, by nie zająć całego CPU). `--target`
buduje tylko wskazany cel (szybciej przy wielu celach).

### Przepis 8 — instalacja i pakowanie (cpack) — WZORZEC
```bash
cmake -S . -B build -DCMAKE_INSTALL_PREFIX="$TMPDIR/instalka"
cmake --build build && cmake --install build         # zainstaluj do prefixu
(cd build && cpack -G TGZ)                            # spakuj (TGZ/DEB/RPM/ZIP)
```
`cmake --install` kopiuje cele/pliki wg reguł `install()` z `CMakeLists.txt` do `CMAKE_INSTALL_PREFIX`
(NIGDY do systemowego `/usr` bez potrzeby — na tym serwerze prefix w `$TMPDIR`/projekcie). `cpack -G`
tworzy pakiet dystrybucyjny.

### Przepis 9 — presety (`CMakePresets.json`) — WZORZEC
```bash
cmake --preset release           # konfiguracja wg presetu z CMakePresets.json
cmake --build --preset release
ctest --preset release
```
`CMakePresets.json` zapisuje zestawy opcji (generator, typ, flagi) pod nazwą — cały zespół używa tych
samych ustawień jednym słowem, bez pamiętania długiej linii `-D...`. Nowoczesny sposób
standaryzacji budowy w projekcie.

### Przepis 10 — wybór kompilatora (gcc vs clang) — WZORZEC
```bash
cmake -S . -B build-clang -G Ninja -DCMAKE_CXX_COMPILER=clang++ -DCMAKE_C_COMPILER=clang
```
`-DCMAKE_CXX_COMPILER`/`-DCMAKE_C_COMPILER` wybierają kompilator (na serwerze są `gcc`/`g++` i `clang`).
Ustaw je przy PIERWSZEJ konfiguracji (świeży `build/`) — zmiana kompilatora w istniejącym cache jest
ignorowana albo błędna; użyj nowego katalogu budowy.

## 5a. Trzy fazy i budowa poza źródłami (model myślenia)

CMake dzieli pracę na trzy wyraźne fazy, których pomylenie jest źródłem większości nieporozumień.
KONFIGURACJA (`cmake -S -B`) czyta `CMakeLists.txt`, wykrywa kompilator, rozwiązuje zależności i pisze
`CMakeCache.txt` + pliki generatora do katalogu budowy — to tu działają `-D...`. GENEROWANIE (część tej
samej komendy) tworzy `build.ninja`/`Makefile`. BUDOWA (`cmake --build`) uruchamia generator, który
kompiluje i linkuje. Testy/instalacja/pakowanie to osobne kroki na gotowym `build/`. Kluczowe: opcje
`-D` działają w KONFIGURACJI — zmiana flagi wymaga rekonfiguracji (albo świeżego `build/`), bo
`CMakeCache.txt` pamięta poprzednie wartości i może zignorować nowe.

Budowa OUT-OF-SOURCE (`-S . -B build`) to nienegocjowalny standard: cały wynik (obiekty, cache,
biblioteki, pliki generatora) ląduje w osobnym `build/`, a drzewo źródeł zostaje czyste. Zalety: pełne
wyczyszczenie to `rm -rf build`, można mieć kilka katalogów budowy naraz (Debug i Release, gcc i clang),
`.gitignore` wyklucza jeden katalog, a nie rozsiane artefakty. Antywzorzec „in-source" (`cmake .` w
korzeniu) rozsiewa pliki budowy między źródłami, psuje `git status` i jest trudny do posprzątania —
nigdy tak nie rób. Na tym serwerze `build/` trzymaj w projekcie albo `$TMPDIR` i kasuj po zadaniu
(dysk 91–92%).

## 5b. CMake 4: polityki i próg minimum 3.5 (specyfika wersji)

CMake 4.2.3 na serwerze wprowadza istotną zmianę zgodności, na którą trzeba uważać przy starszych
projektach. `cmake_minimum_required(VERSION x)` deklaruje, jakich zachowań (polityk) oczekuje projekt.
CMake 4 CAŁKOWICIE USUNĄŁ obsługę wartości poniżej 3.5 — projekt z `cmake_minimum_required(VERSION 3.1)`
NIE skonfiguruje się, z komunikatem „Compatibility with CMake < 3.5 has been removed from CMake"
(zweryfikowano). Są dwie drogi wyjścia. Właściwa: zaktualizuj `CMakeLists.txt` do `cmake_minimum_required
(VERSION 3.5)` (albo lepiej zakresu `VERSION 3.5...4.0`, który mówi „wymaga min. 3.5, ale działa z
politykami do 4.0") — to trwała naprawa. Doraźna: `-DCMAKE_POLICY_VERSION_MINIMUM=3.5` na linii
konfiguracji każe CMake potraktować projekt tak, jakby wymagał 3.5, bez edycji plików — użyteczne, gdy
budujesz cudzy, niezmieniany projekt, ale nie rozwiązuje problemu na stałe.

Warto też znać ostrzeżenie pośrednie (zweryfikowane): dla wartości między 3.5 a 3.10 CMake 4 jeszcze
konfiguruje, ale ostrzega „Compatibility with CMake < 3.10 will be removed from a future version" — to
zapowiedź, że próg będzie rósł. Wniosek dla nowych `CMakeLists.txt` na tym serwerze: deklaruj rozsądnie
wysokie minimum (współczesne projekty używają 3.16–3.25+) i składnię zakresu, żeby uniknąć zarówno
odrzucenia, jak i ostrzeżeń — a przy diagnozie „stary projekt się nie konfiguruje" sprawdź TĘ linię
NAJPIERW, bo to najczęstsza przyczyna na CMake 4.

## 5c. Zależności i struktura projektu (co czytasz w cudzym CMakeLists.txt)

Diagnozując cudzy build, warto rozpoznać podstawowe konstrukcje `CMakeLists.txt`. Cele: `add_executable
(nazwa źródła...)` (program), `add_library(nazwa STATIC|SHARED źródła...)` (biblioteka). Powiązania:
`target_link_libraries(cel PRIVATE|PUBLIC inny_cel/lib)` łączy cele i propaguje flagi/nagłówki;
`target_include_directories(cel PRIVATE|PUBLIC katalog)` dodaje ścieżki nagłówków. Modyfikatory
`PRIVATE`/`PUBLIC`/`INTERFACE` sterują, czy wymaganie propaguje się na cele zależne — to sedno
„nowoczesnego CMake" (opisujesz cele i ich wymagania, nie globalne flagi). `add_subdirectory(katalog)`
wciąga podprojekt, a `find_package(Nazwa REQUIRED)` szuka zainstalowanej zależności (przez pliki
`Config.cmake`/moduły `Find`).

Zależności zewnętrzne dochodzą dwiema drogami, o różnych konsekwencjach na tym serwerze. `find_package`
używa czegoś, co JUŻ jest w systemie (biblioteka + jej pliki dev) — nie pobiera nic z sieci, ale
wymaga, by pakiet był zainstalowany; brak → błąd „Could not find package". `FetchContent`/`ExternalProject`
POBIERAJĄ źródła zależności z sieci podczas konfiguracji i budują je razem z projektem — wygodne, ale
wymagają dostępu do sieci (serwer ma go bezpośrednio) i wydłużają pierwszą konfigurację. W środowisku
odciętym preferuj `find_package` z zależnościami obecnymi w systemie; gdy projekt uparcie używa
`FetchContent`, licz się z pobieraniem i dłuższym pierwszym buildem, a przy braku sieci — z błędem.

Praktyczny wniosek dla diagnozy „build nie przechodzi": czytaj `CMakeLists.txt` od `cmake_minimum_required`
(wersja — sekcja 5b), przez `project(... LANGUAGES ...)` (jakie języki/kompilatory potrzebne), do
`find_package`/`FetchContent` (czego brakuje). Komunikat CMake zwykle wskazuje LINIĘ i brakującą
zależność — nie zgaduj, przeczytaj go. Świeży `build/` (usuń cache) eliminuje połowę „dziwnych" błędów
wynikających ze starych, niespójnych wartości w `CMakeCache.txt` po wcześniejszej, innej konfiguracji.

## 6. Łączenie z innymi programami serwera

- **`ninja`/`make`** — właściwe narzędzia budowy pod spodem (`cmake --build` je woła); Ninja domyślnie.
- **`gcc`/`g++`/`clang`** — kompilatory; wybór przez `-DCMAKE_CXX_COMPILER`.
- **`clangd`** — LSP C/C++ konsumujący `compile_commands.json` (przepis 3) — nawigacja/diagnostyka kodu.
- **`ctest`/`cpack`** — testy i pakowanie zintegrowane z drzewem budowy.
- **`bramka`** — bramka jakości NIE obsługuje C/C++ (tylko Rust/Go/Python/JS). Dla C/C++ testy uruchamiasz
  przez `ctest`, a analiza to `clang-tidy`/`clangd` + `compile_commands.json`. Jeśli w repozytorium są
  też komponenty w językach wspieranych przez `bramka`, ona obejmuje je, a `cmake`/`ctest` — część C/C++.
- **`hyperfine`** — pomiar czasu budowy (Ninja vs Make, `-j` różne).
- **`gdb`/`valgrind`** — debugowanie budowy `Debug`.
- **Weryfikacja:** kod wyjścia każdej fazy, `ctest` (100% passed), uruchomienie zbudowanego binarium,
  `cmake --build build --clean-first` (czy czysta przebudowa przechodzi).

## 7. Wydajność

- **Ninja > Makefiles** na rebuildzie (zweryfikowano 0,037 vs 0,091 s; różnica rośnie z projektem) —
  domyślnie Ninja.
- **Równoległość:** `-j$(nproc)` przyspiesza pełny build; na współdzielonym serwerze rozważ `-j` mniejsze
  niż `nproc`, by nie zająć całego CPU innym usługom.
- **Konfiguracja to koszt jednorazowy** — nie rekonfiguruj bez potrzeby; inkrementalny `cmake --build`
  przebudowuje tylko zmienione cele (Ninja dokładnie śledzi zależności).
- **`build/` rośnie** — czyść po zadaniu; osobne katalogi dla Debug/Release unikają rekonfiguracji, ale
  zajmują więcej miejsca.
- **`ccache`** (jeśli dostępny) + `-DCMAKE_CXX_COMPILER_LAUNCHER=ccache` cache'uje kompilacje między
  buildami — duży zysk przy powtarzalnym budowaniu.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Compatibility with CMake < 3.5 has been removed" | stary `cmake_minimum_required(<3.5)` na CMake 4 | zaktualizuj do `3.5...4.0` albo `-DCMAKE_POLICY_VERSION_MINIMUM=3.5` (przepis 6) |
| zmiana `-D...` ignorowana | `CMakeCache.txt` pamięta starą wartość | usuń `build/` i skonfiguruj od nowa (albo świeży `-B`) |
| pliki budowy w źródłach, `git status` zaśmiecony | in-source build (`cmake .`) | zawsze `-S . -B build` (out-of-source) |
| clangd nie widzi flag/nagłówków | brak `compile_commands.json` | `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` + dowiązanie w korzeniu |
| zmiana kompilatora nie działa | ustawiona na istniejącym cache | nowy katalog budowy z `-DCMAKE_CXX_COMPILER` |
| `find_package` nie znajduje zależności | brak pakietu / brak sieci na FetchContent | zainstaluj zależność systemowo; nie licz na swobodne pobieranie |
| `ctest` „No tests were found" | brak `enable_testing()`/`add_test` albo zły `--test-dir` | dodaj testy w CMakeLists; wskaż właściwy `build/` |
| `cmake --install` pisze do `/usr` | domyślny `CMAKE_INSTALL_PREFIX` | ustaw prefix w `$TMPDIR`/projekcie |
| `Permission denied`/`build/` w `~` | zapis do `~` (0750) | `build/` w `$TMPDIR`/projekcie |

## 9. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`; `build/` out-of-source w `$TMPDIR`/projekcie, nie w `~`.
2. Konfiguracja: `cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_EXPORT_COMPILE_COMMANDS=ON`.
3. Stary projekt (`<3.5`)? → zaktualizuj `cmake_minimum_required` albo `-DCMAKE_POLICY_VERSION_MINIMUM=3.5`.
4. Budowa: `cmake --build build -j` (rozważ mniej niż `nproc` na współdzielonym CPU).
5. Testy: `ctest --test-dir build --output-on-failure`.
6. Zmiana `-D`/kompilatora → świeży `build/` (cache pamięta stare).
7. clangd/LSP: `compile_commands.json` (dowiązanie w korzeniu).
8. Instalacja/pakowanie: prefix w `$TMPDIR`, `cpack -G` do dystrybucji (nie systemowy `/usr`).
9. Presety (`CMakePresets.json`) do standaryzacji zespołowej.
10. Sprzątanie: `rm -rf build` po zadaniu (dysk 91–92%); weryfikuj czystą przebudowę.

## 10. Ścieżka nauki

1. **Pełny cykl.** Przepis 1: configure → build → test na minimalnym projekcie. Zapamiętaj kanoniczną
   linię (Ninja, Release, compile_commands).
2. **Trzy fazy.** Sekcja 5a: konfiguracja vs generowanie vs budowa; dlaczego `-D` wymaga rekonfiguracji;
   out-of-source jako standard.
3. **CMake 4.** Sekcja 5b + przepis 6: próg 3.5, obejście i właściwa naprawa. Najczęstszy błąd starych
   projektów tutaj.
4. **Generatory i typy.** Przepisy 2, 4: Ninja vs Make, Debug vs Release; osobne katalogi budowy.
5. **Testy i LSP.** Przepisy 3, 5: `compile_commands.json` dla clangd, `ctest --output-on-failure`.
6. **Zaawansowane.** Przepisy 8–10: instalacja/`cpack`, presety, wybór kompilatora.
7. **Integracja.** Sekcja 6: `ninja`/`make` pod spodem, `clangd`, granica z `bramka` (C/C++ poza nią),
   `ccache`/`hyperfine` do wydajności. cmake to warstwa konfiguracji — kompiluje generator.

## Licencja

CMake: **BSD 3-Clause** (permisywna) — bez ograniczeń użycia komercyjnego, modyfikacji i redystrybucji.
Zbudowany kod i artefakty są w całości Twoje, niezależnie od licencji samego CMake.
