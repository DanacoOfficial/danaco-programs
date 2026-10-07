---
name: pokrycie-testami-c-cpp
description: "Paczka dwóch narzędzi pokrycia kodu C/C++ — gcovr (raporty wieloformatowe: tekst, HTML, XML Cobertura, JSON, SonarQube) i lcov (klasyczny potok capture+genhtml z bibliotek GCC gcov). Sięgaj po tę paczkę, gdy trzeba zmierzyć, które linie/gałęzie/funkcje kodu C/C++ klienta faktycznie wykonują się podczas testów — bramka jakości przed wdrożeniem, raport do CI (Cobertura dla Jenkins/GitLab), albo wizualny przegląd pokrycia (HTML z podświetleniem linii)."
license: gcovr — BSD 3-Clause; lcov — GPL-2.0. Oba bez ograniczeń użycia komercyjnego (lcov jako narzędzie wiersza poleceń, nie biblioteka wbudowywana).
---

# pokrycie-testami-c-cpp — gcovr i lcov

## 1. Do czego służy i kiedy sięgać

Oba narzędzia przetwarzają surowe dane instrumentacji GCC (`.gcno`/`.gcda`, generowane przy
kompilacji z `--coverage` i uruchomieniu skompilowanego programu) w czytelne raporty pokrycia —
które linie kodu wykonały się choć raz, ile razy, które gałęzie warunków zostały pokryte w obu
kierunkach. `gcovr` to nowoczesne narzędzie jednym poleceniem generujące wiele formatów naraz
(tekst, HTML, XML Cobertura/SonarQube, JSON). `lcov` to klasyczny, starszy potok
(`lcov --capture` → plik `.info` → `genhtml` → raport HTML) — nadal szeroko używany, szczególnie w
istniejących projektach z gotową integracją CI opartą o format `.info`.

**Mocne strony:**
- `gcovr` — jedno polecenie, wiele formatów wyjścia naraz, wygodne do integracji z różnymi systemami
  CI bez uczenia się osobnego narzędzia na format.
- `lcov`/`genhtml` — bardzo czytelny raport HTML z podświetleniem linii kolorem (zielone = pokryte,
  czerwone = nie), szeroko rozpoznawany standard w ekosystemie C/C++.
- Oba czytają te same, standardowe pliki `.gcno`/`.gcda` generowane przez GCC — nie trzeba
  dostosowywać kompilacji pod konkretne narzędzie raportujące, wybór między `gcovr`/`lcov` jest
  wyłącznie kwestią formatu wyjścia.

**Kiedy NIE używać i czym zastąpić:**
- Pokrycie kodu innych języków (Python, JS, Java, Go) — każdy ma własne, natywne narzędzie
  (`coverage`/`nyc`/JaCoCo/`go test -cover`), gcov/gcovr/lcov są specyficzne dla GCC/Clang i C/C++.
- Analiza JAKOŚCI testów wykraczająca poza samo pokrycie (czy testy faktycznie WERYFIKUJĄ zachowanie,
  nie tylko wykonują linie) — pokrycie liniowe 100% nie gwarantuje dobrych testów (patrz przykład w
  skillu `testy-mutacyjne-i-wlasciwosciowe` — mutation testing wykrywa dokładnie tę różnicę).
- Kompilator Clang z własnym formatem `.profraw`/`llvm-cov` zamiast `gcov` — inny potok narzędzi
  (`llvm-profdata`/`llvm-cov`, poza zakresem tej paczki), choć `gcovr` częściowo wspiera też dane
  LLVM w niektórych konfiguracjach.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

Oba polecenia (`gcovr` w `/usr/bin/gcovr`, `lcov`/`genhtml` w `/usr/bin/`) działają w pełni offline,
bez sieci, bez okna, wyłącznie na CPU. Agent Nexusa uruchamia je przez `run_program` w piaskownicy
zadania — kod C/C++ klienta i wynik kompilacji z `--coverage` leżą w katalogu roboczym zadania.
Wymagany jest kompilator z obsługą GCC-kompatybilnej instrumentacji (`gcc`/`g++`, oba dostępne w
`/usr/bin/`) — **kompilacja z flagą `--coverage` jest warunkiem wstępnym dla obu narzędzi**, same
`gcovr`/`lcov` niczego nie kompilują, tylko czytają już wygenerowane dane.

## 3. Przegląd opcji istotnych w praktyce

### gcovr
| Opcja | Działanie |
|---|---|
| `--root ŚCIEŻKA .` | katalog źródłowy (do rozwiązania ścieżek względnych) + katalog do przeszukania |
| (domyślnie) | raport tekstowy na stdout |
| `--html --html-details -o PLIK.html` | raport HTML z osobną stroną per plik źródłowy |
| `--xml -o PLIK.xml` | format Cobertura XML (standard rozumiany przez większość systemów CI) |
| `--json -o PLIK.json` | format JSON — pełne dane per linia/funkcja do przetwarzania programowego |
| `--sonarqube -o PLIK.xml` | format natywny dla SonarQube |
| `--txt-metric branch` (zastępuje przestarzałe `--branches`) | raport tekstowy skupiony na pokryciu gałęzi zamiast linii |
| `--exclude WZORZEC` | wyklucza pliki pasujące do wzorca (np. kod testowy, wygenerowany) |
| `--fail-under-line PROCENT` | kod błędu, gdy pokrycie linii poniżej progu — gotowa bramka CI |

### lcov / genhtml
| Polecenie | Działanie |
|---|---|
| `lcov --capture --directory . --output-file PLIK.info` | zbiera dane `.gcda` do jednego pliku `.info` |
| `genhtml PLIK.info --output-directory KATALOG` | generuje czytelny raport HTML z pliku `.info` |
| `lcov --add-tracefile A.info --add-tracefile B.info -o polaczony.info` | łączy wiele przebiegów (np. testy jednostkowe + integracyjne) w jeden raport |
| `lcov --remove PLIK.info 'WZORZEC' -o przefiltrowany.info` | usuwa pliki pasujące do wzorca z gotowego `.info` (np. nagłówki systemowe) |

## 4. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/pokrycie-testami-c-cpp/`, mały program C z dwiema funkcjami
(`dodaj`, `odejmij`) i rozgałęzieniem `if`/`else` w `main`.

### 4.1 Kompilacja z instrumentacją i dwa uruchomienia (różne ścieżki kodu)
```bash
gcc --coverage -O0 -g prog.c -o prog
./prog          # wywoluje galaz "dodaj" (bez argumentow)
./prog x        # wywoluje galaz "odejmij" (z argumentem)
```
**Wynik próby:** kompilacja 0,03 s, oba uruchomienia natychmiastowe, wygenerowane pliki `prog.gcno`
(1023 B, mapa struktury) i `prog.gcda` (184 B, dane wykonania) — **`-O0` jest ważne**: optymalizacja
kompilatora potrafi scalać/usuwać linie, zniekształcając mapowanie pokrycia na oryginalny kod
źródłowy; dla wiarygodnego raportu pokrycia zawsze kompiluj bez optymalizacji.

### 4.2 `gcov` bezpośrednio (najniższy poziom, bez gcovr/lcov)
```
gcov prog.c
```
**Wynik próby:** natychmiastowe, `Lines executed:100.00% of 7`, plik `prog.c.gcov` z adnotacją PRZY
KAŻDEJ linii liczbą wykonań (`1: int dodaj(...)`, `2: int main(...)` — main wykonany 2 razy, bo
uruchomiono program dwukrotnie). To najniższy poziom — `gcovr`/`lcov` w praktyce automatyzują
dokładnie ten krok dla wielu plików naraz plus dodają czytelniejsze formaty raportu.

### 4.3 lcov — zbieranie danych i raport HTML
```
lcov --capture --directory . --output-file coverage.info
genhtml coverage.info --output-directory raport-html
```
**Wynik próby:** `lcov` 0,40 s — `Summary coverage rate: lines 100.0% (7 of 7), functions 100.0% (3
of 3)`; `genhtml` 0,25 s — katalog `raport-html/` z `index.html` i plikami stylu/ikon (kolorowe
paski `amber.png`/`emerald.png`/`ruby.png` do wizualizacji progu pokrycia). Klasyczny, bardzo
czytelny raport do ręcznego przeglądu przez człowieka.

### 4.4 gcovr — raport tekstowy jednym poleceniem
```
gcovr --root . .
```
**Wynik próby:** 0,11 s, zwięzła tabela: `prog.c 7 7 100%` — najszybszy sposób sprawdzenia pokrycia
bez generowania żadnego pliku, dobry do szybkiego sprawdzenia w trakcie pracy nad kodem.

### 4.5 gcovr — HTML, XML Cobertura i JSON w osobnych wywołaniach
```bash
gcovr --root . --html --html-details -o raport-gcovr.html .
gcovr --root . --xml -o coverage-cobertura.xml .
gcovr --root . --json -o coverage.json .
```
**Wynik próby:** wszystkie trzy 0,12–0,21 s; HTML **2731 B**, XML Cobertura **996 B** (format
rozumiany natywnie przez Jenkins/GitLab CI do wyświetlania trendu pokrycia w interfejsie), JSON z
pełnymi danymi per funkcja (`"name": "dodaj", "execution_count": 1, "blocks_percent": 100.0`) —
gotowe do własnego przetwarzania programowego przez agenta.

### 4.6 gcovr — pokrycie gałęzi (branch coverage)
```
gcovr --root . --branches .
```
**Wynik próby:** 0,09 s, ostrzeżenie o przestarzałej fladze (`--branches` → zalecane
`--txt-metric branch`), ale zadziałało: `Branches 2 2 100%` — oba kierunki instrukcji `if`/`else` w
`main` zostały pokryte dzięki dwóm różnym uruchomieniom z przepisu 4.1 (bez drugiego uruchomienia z
argumentem, gałąź `else` pozostałaby niepokryta mimo że LINIE obu gałęzi formalnie "istnieją" w pliku
— to jest różnica między pokryciem LINII a pokryciem GAŁĘZI, istotna przy ocenie jakości testów).

### 4.7a `--fail-under-line` — próg pokrycia jako bramka jakości CI, potwierdzone OBIE strony bramki
```bash
gcovr --root . --fail-under-line 100 .   # plik z funkcja NIEUZYWANA w main - 66,7% pokrycia linii
gcovr --root . --fail-under-line 50 .    # ten sam plik, nizszy prog
```
**Wynik próby:** na pliku z celowo nieużywaną funkcją (`nieuzywana()`, nigdy nie wywołaną z `main`,
realne pokrycie **66,7%**): próg `100` daje **kod wyjścia 2** i jawny komunikat `(ERROR) failed
minimum line coverage (got 66.7%, minimum 100.0%)`; TEN SAM plik z progiem `50` daje **kod 0** (66,7%
> 50%, próg spełniony) — obie strony bramki potwierdzone na jednym, rzeczywiście częściowo pokrytym
przykładzie (wcześniejsza wersja tego przepisu testowała próg tylko na pliku z pełnym pokryciem, co
nie odróżniało realnie działającej bramki od zawsze-przechodzącej) — gotowe do wstawienia w pipeline
CI (`gcovr --fail-under-line 80 . || exit 1`) bez ręcznego parsowania procentów z tekstu raportu.

### 4.7b `gcovr -s`/`--print-summary` — zwięzłe podsumowanie pod tabelą
```bash
gcovr --root . -s .
```
**Wynik próby:** dodaje do zwykłej tabeli (przepis 4.4) trzy dodatkowe linie zbiorcze: `lines: 100.0%
(2 out of 2)`, `functions: 100.0% (2 out of 2)`, `branches: 0.0% (0 out of 0)` (gałęzie 0 na 0 — kod
bez rozgałęzień w tym mikroteście, nie błąd) — trzy niezależne metryki widoczne od razu bez liczenia
ich ręcznie z tabeli per plik, przydatne przy projekcie z wieloma plikami źródłowymi.

### 4.7b2 `lcov --summary` — ten sam skrót w formacie lcov, bez `--capture`
```bash
lcov --summary c.info
```
**Wynik próby:** na już zebranym wcześniej pliku `.info` (bez ponownego `--capture`) — zwięzłe
podsumowanie w formacie lcov (`lines.......: 100.0% (2 of 2 lines)`) — szybszy sposób sprawdzenia
JEDNEJ liczby procentowej niż generowanie pełnego raportu HTML przez `genhtml` tylko po to, żeby ją
odczytać z górnej belki strony.

### 4.7c `lcov --list` — tabela per plik bez generowania HTML
```bash
lcov --list c.info
```
**Wynik próby:** czytelna tabela tekstowa w konsoli — nagłówek `|Lines |Functions`, wiersz per plik
(`p.c | 100% 8| 100% 2`) i wiersz `Total` — dokładnie te same dane co w `genhtml` (przepis 4.3), ale
bez generowania katalogu z plikami HTML/CSS/obrazkami — szybszy podgląd "na szybko" w terminalu przy
iteracyjnej pracy nad testami, `genhtml` dopiero gdy raport ma trafić do człowieka poza terminalem.

### 4.7d `genhtml --title` — własny tytuł raportu HTML
```bash
genhtml c.info --output-directory raport --title "Raport Nexus - modul klasyfikuj"
grep -o "<title>.*</title>" raport/index.html
```
**Wynik próby:** `<title>LCOV - Raport Nexus - modul klasyfikuj</title>` — podany tytuł trafił
DOSŁOWNIE do znacznika `<title>` strony (z automatycznym prefiksem `LCOV - ` dodanym przez
narzędzie) — przydatne przy generowaniu raportu dla KONKRETNEGO klienta/modułu, żeby zakładka
przeglądarki/plik od razu identyfikował, czego dotyczy, zamiast domyślnego, generycznego tytułu.

### 4.7 Wersje narzędzi potwierdzone w środowisku testowym
```
gcc --version | head -1
gcov --version | head -1
```
**Wynik próby:** GCC/gcov w wersji **15.2.0** (potwierdzone przez log `lcov` — `Found gcov version:
15.2.0`) — dopasowanie wersji `gcov` do wersji `gcc`, którym skompilowano kod, ma znaczenie: format
plików `.gcno`/`.gcda` bywa niezgodny między znacząco różnymi wersjami GCC, `lcov`/`gcovr` ostrzegają
albo błądzą, gdy próbują czytać dane z niepasującej wersji instrumentacji.

### 4.8 Projekt CMake + CTest: opcja pokrycia, wykluczenie testów, progi linii i gałęzi (sprawdzone 01.10.2026 na danaco-nexus)

```cmake
# CMakeLists.txt (fragment)
option(POKRYCIE "Instrumentacja pokrycia" OFF)
if(POKRYCIE)
  add_compile_options(--coverage -O0 -g)
  add_link_options(--coverage)
endif()
add_library(kwoty src/kwoty.c)
enable_testing()
add_executable(test_kwoty tests/test_kwoty.c)
target_link_libraries(test_kwoty kwoty)
add_test(NAME kwoty COMMAND test_kwoty)
```
```bash
cmake -S . -B build -G Ninja -DPOKRYCIE=ON && cmake --build build && (cd build && ctest --output-on-failure)
gcovr -r . --object-directory build --exclude tests/ --txt --branches --fail-under-line 90 --fail-under-branch 80
# src/kwoty.c   4 branches, 3 taken, 75%, Missing: 2
# (ERROR) failed minimum branch coverage (got 75.0%, minimum 80.0%)          kod wyjścia 4 (0,07 s)
gcovr -r . --object-directory build --exclude tests/ --cobertura cobertura.xml --html-details html/ --json-summary podsum.json
jq -c '{line_percent, branch_percent, function_percent}' podsum.json
# {"line_percent":100.0,"branch_percent":75.0,"function_percent":100.0}
```
**Pokrycie linii 100 % przy niesprawdzonej ścieżce błędu**: `if (stawka < 0) return -1;` leży w jednej
linii – wykonanie warunku liczy linię jako pokrytą, choć `return -1` nigdy nie zadziałał. Dlatego bramka
musi obejmować **gałęzie** (`--branches`, `--fail-under-branch`). Kody wyjścia gcovr (sprawdzone): próg linii niespełniony – 2 (także gdy jednocześnie zawiodą gałęzie),
same gałęzie – 4, próg funkcji – 2, wszystko spełnione – 0; w bramce traktuj każdy kod ≠ 0 jako porażkę. Jedno wywołanie może zapisać kilka formatów
naraz (Cobertura dla CI, HTML dla ludzi, JSON dla skryptu). `--exclude tests/` – kod testów nie zawyża
pokrycia. Instrumentacja w osobnym katalogu `build` z opcją CMake – wydania budujesz bez `--coverage`.

### 4.9 Pokrycie źródłowe LLVM (clang): dokładniejsze gałęzie i regiony

```bash
clang -O0 -fprofile-instr-generate -fcoverage-mapping kwoty.c -o kwoty
LLVM_PROFILE_FILE="prof-%p.profraw" ./kwoty       # 123.00
LLVM_PROFILE_FILE="prof-%p.profraw" ./kwoty 0     # 100.00
llvm-profdata merge -sparse prof-*.profraw -o razem.profdata
llvm-cov report ./kwoty -instr-profile=razem.profdata
# kwoty.c  Regions 11 / Missed 1 / 90.91%  Functions 100%  Lines 100%  Branches 6 / Missed 1 / 83.33%
llvm-cov show ./kwoty -instr-profile=razem.profdata -show-branches=count
#     4|      2|    if (stawka < 0) return -1;
#   |  Branch (4:9): [True: 0, False: 2]                  ← dokładnie widać, która strona warunku nie wystąpiła
llvm-cov export ./kwoty -instr-profile=razem.profdata -format=lcov > kwoty.lcov && genhtml -q kwoty.lcov -o html-llvm
```
`%p` w nazwie pliku profilu – osobny plik na proces (testy równoległe nie nadpisują się nawzajem),
`merge` łączy przebiegi. Pokrycie „regionów” wykrywa niewykonane fragmenty wewnątrz linii (tu
`return -1`), czego gcov nie pokazuje. Eksport do formatu lcov pozwala użyć tych samych narzędzi raportowych
(genhtml, Codecov, SonarQube) co dla GCC. Wybór: projekt budowany GCC → gcov/gcovr/lcov; clang → LLVM.

### 4.10 Łączenie przebiegów i linia bazowa zerowa (lcov -a)

Gdy testy biegną w kilku przebiegach (różne argumenty, różne zestawy testów, różne maszyny CI),
każdy przebieg zbierz osobno i połącz. Linia bazowa zerowa (`-c -i`) dopisuje pliki, których
żaden test nie dotknął – bez niej raport pomija je i zawyża wynik.

```bash
gcc --coverage -O0 -g p.c -o p
lcov -q -c -i -d . -o zero.info                         # linia bazowa: 0 z 11 linii
./p x; lcov -q -c -d . --rc branch_coverage=1 -o r1.info
lcov -q -z -d .                                         # wyzeruj liczniki .gcda między przebiegami
./p y; lcov -q -c -d . --rc branch_coverage=1 -o r2.info
lcov -q -a zero.info -a r1.info -a r2.info --rc branch_coverage=1 -o razem.info
lcov --summary razem.info --rc branch_coverage=1
```

Wynik zmierzony na serwerze (lcov 2.0, gcc): r1 – linie 54,5% (6/11), gałęzie 33,3% (2/6);
r2 – linie 63,6% (7/11), gałęzie 50,0% (3/6); połączone – linie 72,7% (8/11), gałęzie 66,7% (4/6).
Funkcja `nieuzywana()` pozostaje niepokryta we wszystkich – i dzięki linii bazowej widać ją także
w plikach, których żaden test nie wywołał.

Uwagi:
- `--rc branch_coverage=1` podawaj przy KAŻDYM wywołaniu (zbieranie, łączenie, podsumowanie,
  genhtml `--branch-coverage`) – pominięcie na jednym etapie gubi dane gałęzi.
- Przy `-c -i` linia bazowa nie ma gałęzi („branches: no data found”) – to normalne.
- Na CI: każdy job zapisuje `rN.info` jako artefakt, job końcowy łączy `lcov -a` i dopiero
  na wyniku łącznym sprawdza progi.

## 5. Jakość, wydajność, limity, pułapki

- **Kompiluj z `-O0`** (przepis 4.1) — optymalizacja zniekształca mapowanie linii, dając mylące
  wyniki pokrycia.
- **Pokrycie LINII ≠ pokrycie GAŁĘZI** (przepis 4.6) — 100% pokrycia linii nie gwarantuje, że każdy
  WARUNEK był testowany w obu kierunkach; dla krytycznego kodu (walidacja, logika bezpieczeństwa)
  żądaj/sprawdzaj pokrycie gałęzi, nie tylko linii.
- **`--branches` w gcovr jest przestarzałe** — używaj `--txt-metric branch` w nowych skryptach,
  stara flaga nadal działa (z ostrzeżeniem), ale może zniknąć w przyszłych wersjach.
- **Wydajność:** wszystkie testowane operacje na małym pliku to ułamki sekund (0,03–0,40 s) — dla
  dużego projektu klienta z tysiącami plików czas rośnie proporcjonalnie do liczby jednostek
  kompilacji, ale sam etap raportowania (gcovr/lcov, po skompilowanym już kodzie) pozostaje relatywnie
  szybki względem czasu samej kompilacji+testów.
- **Limit:** oba narzędzia pokazują TYLKO to, co gcov/GCC potrafi zinstrumentować — kod
  zoptymalizowany bez `--coverage`, kod w bibliotekach zewnętrznych bez własnej instrumentacji, oraz
  kod wykonywany w innym procesie/wątku bez poprawnego zrzutu `.gcda` przy zakończeniu, nie pojawi
  się w raporcie.

- **Wybór gcovr kontra lcov nie jest wykluczający się** — oba czytają te same pliki `.gcno`/`.gcda`,
  więc można uruchomić jedno do szybkiego podglądu tekstowego (`gcovr`) i drugie do finalnego,
  czytelnego raportu HTML dla klienta (`lcov`/`genhtml`) w tym samym zadaniu bez konfliktu, na
  dokładnie tych samych danych wejściowych wygenerowanych jednym przebiegiem testów, bez potrzeby
  uruchamiania testów dwukrotnie tylko po to, żeby uzyskać dwa różne formaty tego samego raportu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`cargo-mutants`/`stryker`** (skill `testy-mutacyjne-i-wlasciwosciowe`) — uzupełniająca warstwa:
  pokrycie mówi "czy linia się wykonała", mutation testing mówi "czy test faktycznie WYKRYJE błąd w
  tej linii" — 100% pokrycia z 0% wykrywalności mutacji (jak w przykładzie JS tamtego skilla) to
  sygnał testów niskiej jakości mimo pozornie pełnego pokrycia.
- **CI/CD** — format Cobertura XML (`gcovr --xml`) jest szeroko rozpoznawany do wyświetlania trendu
  pokrycia w GitLab/Jenkins bez dodatkowego przetwarzania.
- **Weryfikacja wyniku:** `gcovr --fail-under-line 80 .` jako gotowa bramka CI (kod niezerowy, gdy
  pokrycie poniżej progu); dla `lcov`/`genhtml` sprawdzaj linię `Summary coverage rate` w wyjściu
  `lcov --capture` jako szybką liczbę bez otwierania wygenerowanego HTML.

Dla projektów klienta korzystających z systemów budowania wyższego poziomu (CMake, Meson) zamiast
ręcznej kompilacji `gcc --coverage` jak w przepisach wyżej — oba systemy mają natywne opcje
włączające tę samą instrumentację (`-DCMAKE_CXX_FLAGS="--coverage"` dla CMake, `b_coverage=true` dla
Meson) — mechanizm leżący pod spodem (pliki `.gcno`/`.gcda`, czytane identycznie przez `gcovr`/
`lcov`) pozostaje ten sam niezależnie od tego, jak zbudowano projekt — agent może więc zaproponować
klientowi włączenie pokrycia bez zmiany samego narzędzia budowania, tylko dopisując odpowiednią
flagę do istniejącej konfiguracji CMake/Meson.

## Checklista

- [ ] Instrumentacja tylko w osobnej konfiguracji budowy (`-DPOKRYCIE=ON`, `--coverage -O0 -g` albo clang
      `-fprofile-instr-generate -fcoverage-mapping`), nigdy w wydaniu.
- [ ] Testy uruchomione wszystkie (CTest), dane pokrycia z każdego przebiegu połączone (`lcov -a`, `llvm-profdata merge`).
- [ ] Kod testów i zależności zewnętrzne wykluczone (`--exclude tests/`, `--exclude third_party/`).
- [ ] Bramka na liniach **i gałęziach** (`--fail-under-line`, `--fail-under-branch`), progi uzgodnione z klientem.
- [ ] Raporty: Cobertura/lcov dla CI i SonarQube, HTML dla ludzi, JSON-summary dla skryptów.
- [ ] Przy zmianach kodu – pokrycie nowych linii (różnicowe, np. `diff-cover cobertura.xml` w projekcie), nie tylko całości.

## Ścieżka nauki

1. Przepisy 4.1–4.4 – instrumentacja, gcov, lcov, gcovr tekstowo.
2. Przepisy 4.5–4.7d – formaty, gałęzie, progi, podsumowania.
3. Przepis 4.8 – projekt CMake/CTest z bramką gałęzi.
4. Przepis 4.9 – pokrycie źródłowe LLVM (regiony, gałęzie w linii).
5. Przepis 4.10 – łączenie przebiegów i linia bazowa zerowa.

## 7. Licencja

`gcovr` jest na licencji **BSD 3-Clause** — bez ograniczeń użycia komercyjnego. `lcov` jest na
licencji **GPL-2.0** — jako samodzielne narzędzie wiersza poleceń przetwarzające dane pokrycia
(nie biblioteka wbudowywana w kod klienta), użycie do generowania raportów nie nakłada zobowiązań
licencyjnych na sam analizowany kod C/C++.
