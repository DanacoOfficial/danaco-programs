---
name: webassembly
description: "Pełny łańcuch narzędzi WebAssembly na serwerze: `emcc` (Emscripten 3.1.69 — kompiluje C/C++ do WASM/JS), `wasm-opt` (Binaryen 133 — optymalizuje gotowy moduł .wasm), `wasm-objdump`/`wasm2wat` (wabt 1.0.42 — pokazują budowę modułu, disasembler, konwersja do postaci tekstowej WAT), `wasmtime` (49.0.1 — uruchamia moduły WASM/WASI poza przeglądarką). Użyj tego skilla, gdy zadanie klienta wymaga: skompilowania istniejącego kodu C/C++ do WebAssembly na stronę WWW, uruchomienia/ przetestowania modułu .wasm bez przeglądarki, zmniejszenia rozmiaru gotowego modułu .wasm, zbadania zawartości cudzego pliku .wasm (jakie funkcje eksportuje/importuje), albo przygotowania biblioteki WASM wywoływanej z linii poleceń lub z Node.js/przeglądarki."
license: >
  emcc/Emscripten — MIT (część komponentów University of Illinois/NCSA, zgodna z MIT). wasm-opt/
  Binaryen — Apache-2.0. wasm-objdump, wasm2wat/wabt — Apache-2.0. wasmtime — Apache-2.0 WITH
  LLVM-exception. Wszystkie cztery są w pełni permisywne, bez ograniczeń użycia komercyjnego.
---

# WebAssembly na serwerze — emcc + wasm-opt + wasm-objdump/wasm2wat + wasmtime

## 1. Do czego służy i kiedy sięgać

Te cztery programy razem pokrywają CAŁY cykl życia modułu WebAssembly poza przeglądarką: **emcc**
kompiluje kod źródłowy C/C++ do formatu `.wasm` (samodzielnego albo z towarzyszącym plikiem `.js`
integrującym go z przeglądarką/Node.js), **wasm-opt** dodatkowo zmniejsza i optymalizuje gotowy
moduł, **wasm-objdump**/**wasm2wat** pozwalają zajrzeć do środka dowolnego pliku `.wasm` (własnego
albo dostarczonego przez klienta) bez dekompilacji, **wasmtime** uruchamia gotowy moduł natywnie na
serwerze — do testów, automatyzacji, albo jako lekki sandbox do uruchamiania niezaufanego kodu.

**Mocne strony:**
- Cała droga „kod C → działający moduł WASM" mieści się w kilku poleceniach, w pełni offline, bez
  przeglądarki i bez Node.js.
- `wasmtime` daje NATYWNE (JIT/Cranelift) wykonanie modułu WASM z prędkością bliską kodowi natywnemu —
  dobry sposób na przetestowanie modułu WASM klienta bez uruchamiania całej aplikacji webowej.
- `wasm-objdump`/`wasm2wat` pozwalają zweryfikować DOWOLNY plik `.wasm` (także nie swojego autorstwa)
  bez zaufania do dokumentacji — sekcje, importy, eksporty, kod widoczne wprost.
- `wasm-opt` potrafi dodatkowo zmniejszyć moduł już zoptymalizowany przez `emcc -O3` (patrz przepis 5)
  — dobre ostatnie ogniwo przed wysłaniem modułu na produkcyjną stronę WWW klienta.

**Kiedy NIE używać:**
- Kod źródłowy w Rust → toolchain Rust ma własny cel kompilacji `wasm32-*` przez `cargo build --target
  wasm32-unknown-unknown` (rejestr serwera: `cargo`/`rustc`), `emcc` jest dla C/C++.
- Potrzeba uruchomienia modułu WASM WEWNĄTRZ prawdziwej przeglądarki (z DOM, Canvas, WebGL) → to
  wymaga faktycznej przeglądarki (`chrome`/`playwright` z rejestru), `wasmtime` daje środowisko WASI
  (system plików, argumenty, stdout), nie DOM.
- Bardzo duży, złożony projekt C++ z wieloma zależnościami systemowymi → sam `emcc` sobie poradzi, ale
  konfiguracja (CMake + Emscripten toolchain file) wykracza poza zakres tego skilla — patrz ogólne
  narzędzia budowania (`cmake`, rejestr serwera) z odpowiednim plikiem toolchain Emscriptenu.

## 2. Uruchamianie na serwerze Nexusa

Wszystkie cztery polecenia są w PATH: `emcc` (Emscripten **3.1.69**), `wasm-opt` (Binaryen, wersja
**133**), `wasm-objdump`/`wasm2wat` (wabt **1.0.42**), `wasmtime` (**49.0.1**, build z Cranelift).
Wersje potwierdzone `<polecenie> --version` na ns341156 28.09.2026.

## 3. Warunki pracy agenta

Z `_zrodla/srodowisko-pracy-agenta.txt`:

> Środowisko pracy — run_program uruchamia program w piaskownicy. [...] Liczy tylko procesor [...].
> Limity run_program: czas `limit_s` domyślnie 600 s, najwyżej 3600 s [...]

Cały ten łańcuch narzędzi działa **w 100% lokalnie i offline** — kompilacja C/C++→WASM, optymalizacja,
inspekcja i uruchomienie modułu nie wymagają sieci w ogóle (żadnego pobierania zależności w typowym
przypadku — `emcc` ma już wbudowany sysroot na dysku serwera). To dobra wiadomość: pełny cykl z
przepisów 1-12 da się wykonać w każdej piaskownicy `run_program` bez zastrzeżeń sieciowych. Jedyne
ograniczenie praktyczne to limit czasu (600/3600 s) — kompilacja małych/średnich plików C/C++ trwa
ułamki sekundy do pojedynczych sekund (patrz czasy w przepisach), więc nie jest to realny problem
poza bardzo dużymi projektami wieloplikowymi.

## 4. Przegląd opcji istotnych w praktyce

- `emcc -O0/-O1/-O2/-O3` — poziom optymalizacji (jak gcc/clang) — wpływa i na szybkość WYKONANIA, i na
  rozmiar wynikowego `.wasm`.
- `emcc -s STANDALONE_WASM` — buduje moduł jako samodzielny plik WASI (bez konieczności towarzyszącego
  JS) — do uruchomienia przez `wasmtime` albo dowolny inny runtime WASI.
- `emcc -s EXPORTED_FUNCTIONS=_nazwa1,_nazwa2` (z podkreśleniem przed nazwą C!) — które funkcje mają
  być widoczne z zewnątrz modułu.
- `emcc --no-entry` — buduje moduł jako „reaktor"/bibliotekę: BEZ traktowania `main()` jako punktu
  wejścia (moduł nie uruchamia niczego sam, tylko eksportuje wybrane funkcje do wywołania z zewnątrz).
  **Pułapka:** `--no-entry` razem z `_main` na liście `EXPORTED_FUNCTIONS` kończy się błędem konsolidacji
  (`symbol exported via --export not found: main`) — patrz sekcja 6.
- `emcc plik.c -o plik.js` (bez `-s STANDALONE_WASM`) — domyślny tryb „przeglądarkowy": generuje `.js`
  (glue kod) + `.wasm`, gotowe do wczytania `<script src="plik.js">` albo `require()` w Node.
- `wasm-opt -O1..-O4/-Oz/-Os` — poziomy optymalizacji Binaryenu (`-Oz` = agresywna redukcja rozmiaru
  kosztem czasu kompilacji, dobra do produkcyjnego wdrożenia na stronę WWW).
- `wasm-objdump -h` (nagłówki sekcji), `-x` (pełne szczegóły: importy/eksporty/nazwy), `-d`
  (disasembler kodu funkcji), `-s` (zrzut heksadecymalny sekcji).
- `wasm2wat plik.wasm -o plik.wat` / `wat2wasm plik.wat -o plik.wasm` — konwersja binarny↔tekstowy
  (WAT — WebAssembly Text format), przydatne do ręcznego czytania/edycji małych fragmentów.
- `wasmtime run plik.wasm [argumenty]` — uruchomienie modułu z `main()` (WASI), argumenty trafiają do
  `argv` modułu. `wasmtime run --invoke <funkcja> plik.wasm <argumenty_funkcji>` — wywołanie
  KONKRETNEJ eksportowanej funkcji zamiast `main` (oznaczone jako eksperymentalne dla funkcji z
  argumentami/wynikiem w wersji 49.0.1, ale działa poprawnie w testach — patrz przepis 10).

## 5. Przepisy krok po kroku (przetestowane 28.09.2026 na ns341156)

Materiał źródłowy — `liczby.c` (funkcje `czy_pierwsza`, `fibonacci`, oraz `main` wypisujący wynik obu
przez WASI stdout), zapisany w `proby/liczby.c`.

**1. Kompilacja modułu samodzielnego (STANDALONE_WASM, z `main`) bez optymalizacji:**
```
emcc liczby.c -O0 -s STANDALONE_WASM -o liczby-o0.wasm
```
Wynik: plik **15 102 B**, czas kompilacji 0,366 s.

**2. Ta sama kompilacja z pełną optymalizacją emcc:**
```
emcc liczby.c -O3 -s STANDALONE_WASM -o liczby-o3.wasm
```
Wynik: plik **7231 B** (mniej niż połowa wersji `-O0`), czas 0,437 s — `-O3` w Emscriptenie już samo
w sobie mocno redukuje rozmiar (eliminacja martwego kodu, mniej metadanych debugowania).

**3. Kompilacja w domyślnym trybie przeglądarkowym (JS glue + osobny .wasm):**
```
emcc liczby.c -O2 -o liczby.js
```
Wynik: `liczby.js` (12 655 B, kod integrujący) + `liczby.wasm` (7365 B), czas 0,536 s. Ten wariant
(bez `STANDALONE_WASM`) generuje dodatkowo warstwę JS ładującą moduł — właściwy wybór, gdy moduł ma
trafić na stronę WWW klienta, w przeciwieństwie do wariantów 1-2 przeznaczonych do uruchomienia przez
`wasmtime`.

**4. Moduł biblioteczny/„reaktor" — eksport tylko wybranych funkcji, bez `main` jako punkt wejścia:**
```
emcc liczby.c -O3 -s STANDALONE_WASM -s EXPORTED_FUNCTIONS=_czy_pierwsza,_fibonacci --no-entry \
  -o liczby-lib.wasm
```
Wynik: plik **441 B** — drastycznie mniejszy niż warianty z `main` (żadnego kodu obsługi stdio/libc
potrzebnego tylko do `printf`). To właściwy wybór, gdy moduł ma być WYWOŁYWANY jako biblioteka funkcji
(patrz przepis 10), a nie uruchamiany jako samodzielny program.

**5. Dodatkowa optymalizacja przez `wasm-opt` na wersji `-O0` (pokazuje realny wkład Binaryenu ponad
to, co już zrobił emcc):**
```
wasm-opt -O3 liczby-o0.wasm -o liczby-o0-wasmopt.wasm
```
Wynik: 15 102 B → **13 349 B** (redukcja ~12%). Dla porównania `emcc -O3` od razu (przepis 2) dał 7231
B — czyli optymalizacje NA POZIOMIE ŹRÓDŁA (emcc) są tu skuteczniejsze niż optymalizacja POST-HOC
(wasm-opt) na kodzie już zbudowanym bez optymalizacji. Praktyczny wniosek: zawsze kompiluj od razu z
`-O3`, a `wasm-opt` traktuj jako DODATKOWY, końcowy krok na już zoptymalizowanym module (typowo daje
mniejszy, ale wciąż użyteczny dodatkowy zysk rzędu kilku-kilkunastu procent).

**6. Inspekcja nagłówków sekcji modułu (bez dekompilacji, sama struktura):**
```
wasm-objdump -h liczby-o3.wasm
```
Wynik: 10 sekcji (`Type`, `Import` count=4, `Function` count=20, `Table`, `Memory`, `Global`,
`Export` count=7, `Elem`, `Code` count=20, `Data`) — natychmiastowy przegląd złożoności modułu bez
otwierania go w edytorze binarnym.

**7. Pełna lista eksportów modułu bibliotecznego (weryfikacja, że dokładnie te funkcje są widoczne
na zewnątrz, nic więcej):**
```
wasm-objdump -x liczby-lib.wasm | grep -A5 "Export\["
```
Wynik:
```
Export[7]:
 - memory[0] -> "memory"
 - func[1] <czy_pierwsza> -> "czy_pierwsza"
 - func[2] <fibonacci> -> "fibonacci"
 - table[0] -> "__indirect_function_table"
 - func[0] <_initialize> -> "_initialize"
```
Dokładnie te dwie funkcje biznesowe (plus standardowe `memory`/`_initialize`/tabela funkcji
Emscriptenu) — potwierdza, że `EXPORTED_FUNCTIONS` z przepisu 4 zadziałało zgodnie z zamiarem.

**8. Konwersja do postaci tekstowej WAT (czytelna dla człowieka, do ręcznej inspekcji/edycji):**
```
wasm2wat liczby-lib.wasm -o liczby-lib.wat
wc -l liczby-lib.wat
```
Wynik: 143 linie tekstu S-expression (`(module (type ...) (func ...) ...)`) — czytelne dla kogoś
znającego podstawy WASM, dobra metoda weryfikacji „co naprawdę robi ten moduł" bez specjalistycznego
dekompilatora.

**9. Uruchomienie modułu z `main()` przez `wasmtime` (pełny WASI, stdout):**
```
wasmtime run liczby-o3.wasm
```
Wynik:
```
Liczby pierwsze do 30: 2 3 5 7 11 13 17 19 23 29
Fibonacci(15) = 610
```
Poprawny wynik identyczny z natywnym uruchomieniem tego samego kodu C, czas <10 ms.

**10. Wywołanie KONKRETNEJ funkcji eksportowanej z modułu bibliotecznego, z argumentem i odczytem
wyniku (bez pisania żadnego kodu hosta):**
```
wasmtime run --invoke fibonacci liczby-lib.wasm 10   # -> 55
wasmtime run --invoke czy_pierwsza liczby-lib.wasm 17   # -> 1 (pierwsza)
wasmtime run --invoke czy_pierwsza liczby-lib.wasm 18   # -> 0 (niepierwsza)
```
Wynik: wszystkie trzy poprawne (`fibonacci(10)=55`, `17` pierwsza, `18` niepierwsza), czas każdego
wywołania ok. 9 ms. `wasmtime` wypisuje ostrzeżenie „using `--invoke` with a function that takes
arguments is experimental" — nieszkodliwe w tej wersji (49.0.1), wynik jest poprawny, ale warto
wspomnieć klientowi że ta droga wywołania jest oznaczona jako eksperymentalna przez sam projekt
wasmtime (może się zmienić w przyszłych wersjach).

**11. Porównanie rozmiarów wszystkich wariantów budowy (podsumowanie przepisów 1-5):**
```
ls -la liczby-o0.wasm liczby-o0-wasmopt.wasm liczby-o3.wasm liczby-lib.wasm
```
Wynik: 15 102 B (`-O0`) → 13 349 B (`-O0` + `wasm-opt -O3`) → 7231 B (`-O3` wprost) → 441 B (moduł
biblioteczny bez `main`/stdio). Gotowa tabela do pokazania klientowi, który wariant wybrać zależnie od
tego, czy moduł ma być programem czy biblioteką wywoływaną z zewnątrz.

**12. Disasembler pojedynczej funkcji (weryfikacja logiki na poziomie instrukcji WASM, np. przy
podejrzeniu o błąd kompilatora albo przy audycie bezpieczeństwa cudzego modułu):**
```
wasm-objdump -d liczby-lib.wasm | head -25
```
Wynik: czytelna disasemblacja `func[1] <czy_pierwsza>` instrukcja po instrukcji
(`i32.const 2`, `local.set 1`, `i32.lt_s`, `if`/`return`...) — dokładnie odzwierciedla logikę
źródłowej pętli sprawdzającej podzielność.

Razem 12 przetestowanych kroków. Pełny log w `proby/test1.sh` i `proby/wynik-wasm.txt`, źródło w
`proby/liczby.c`.

## 5a. Przenośność kodu C do WASM i realny koszt wydajności (sprawdzone 02.10.2026)

**Pułapka nr 1 — `long` ma 32 bity w wasm32.** Program (najdłuższy ciąg Collatza < 3 mln,
`unsigned long n`, `3*n+1`) dał **różne wyniki**: natywnie `2298025 559`, pod `wasmtime`
`2978841 531` — bez błędu i ostrzeżenia (przepełnienie 32-bitowe). Rozmiary typów
(`printf sizeof`): natywnie x86_64 `long=8, long long=8, void*=8`; wasm32 `long=4, long long=8,
void*=4`. Naprawa: typy o stałej szerokości (`uint64_t`, `int64_t` z `<stdint.h>`) w kodzie
przenoszonym do WASM; po zmianie oba wyniki `2298025 559`. **Zawsze porównuj wynik wersji WASM z
natywną na tych samych danych** (przepis 9 to pokazuje dla małych liczb — duże wartości są
ważniejsze).

**Wydajność (ten sam kod z `uint64_t`, `-O3`):** natywnie (gcc) 0,352 s, `wasmtime run` 0,430 s —
WASM ~1,2× wolniej (Cranelift JIT, w czasie zawarta kompilacja modułu). Ten sam kod w trybie
przeglądarkowym (`emcc -O3 c.c -o c.js`) pod Node: 0,471 s. `wasm-opt -Oz` na module już
zbudowanym z `-O3`: 14 065 → 13 986 B (−0,6%) — po `emcc -O3` dodatkowy `wasm-opt` daje mało;
duży zysk rozmiaru daje dopiero eliminacja `printf`/stdio (moduł biblioteczny, przepis 4).

**Pułapka nr 2 — pamięć bibliotek (`EM_CACHE`) jest w programie tylko do odczytu.** Instalacja ma
zamrożony cache bibliotek (`FROZEN_CACHE`, `root`, bez zapisu — zasada właściciela 02.10.2026: programy
jak `/usr`) z wariantami zbudowanymi przy instalacji, w tym `-flto`, `-fsanitize=address` i porty
(`-sUSE_ZLIB=1`). Nakładki `emcc`/`em++` (od 02.10.2026):
- gdy wariantu w programie brak (np. `-sMEMORY64`: `FROZEN_CACHE is set, but cache file is missing:
  "sysroot/lib/wasm64-emscripten/…"`), polecenie powtarza się samo raz z
  `EM_CACHE=$DANACO_KONTO/emscripten-cache` (pamięć konta; Emscripten buduje tam ze źródeł programu
  tylko to, czego wymaga ta konfiguracja — `-sMEMORY64`: 7 s, 36 MB); na stderr idzie komunikat
  „powtarzam z EM_CACHE=…”;
- własna `EM_CACHE` poza programami (katalog projektu albo konta) działa we wszystkich nakładkach
  `em*` (nakładka ustawia wtedy `EM_FROZEN_CACHE=0`); `emcmake`/`emmake` nie powtarzają polecenia —
  dla nich ustaw `EM_CACHE` z góry, gdy budowa wymaga wariantu spoza programu;
- `EM_CACHE` wskazująca `/danaco-nexus/danaco-programs` jest ignorowana; nigdy nie buduj bibliotek w programie.

**Pułapka nr 3 — dostęp do plików.** Moduł `-s STANDALONE_WASM` z `fopen("wynik.txt","w")`:
`wasmtime run c.wasm` → `fopen` zwraca `NULL` (piaskownica WASI bez katalogów), ale **także**
`wasmtime run --dir . c.wasm` nie dał dostępu (szczegóły i obejścia:
`references/wasi-i-dodatkowe-uwagi.md`). Projektuj moduł tak, by dane szły przez stdin/stdout
albo argumenty, a pliki obsługiwał host.

## 6. Jakość, wydajność, pułapki

- **Wydajność kompilacji:** wszystkie kompilacje małego pliku C (kilkadziesiąt linii) trwały
  0,3-0,5 s — dla typowych zadań klienta (pojedyncze funkcje, małe biblioteki) czas kompilacji nie
  jest czynnikiem ograniczającym nawet przy limicie 600 s `run_program`. Dla większych projektów
  wieloplikowych czas rośnie w przybliżeniu liniowo z liczbą jednostek kompilacji.
- **Pułapka — `--no-entry` + `_main` w `EXPORTED_FUNCTIONS`:** kończy się błędem konsolidatora
  `symbol exported via --export not found: main` (sprawdzone empirycznie, patrz sekcja 4). Zasada:
  jeśli moduł ma mieć punkt wejścia `main()` uruchamiany przez `wasmtime run` — NIE dodawaj
  `--no-entry` i NIE wymieniaj `_main` w `EXPORTED_FUNCTIONS` (jest eksportowany automatycznie, patrz
  przepisy 1-2). Jeśli moduł ma być czystą biblioteką funkcji — dodaj `--no-entry` i wymień WYŁĄCZNIE
  funkcje biznesowe w `EXPORTED_FUNCTIONS`, bez `_main` (przepis 4).
- **Pułapka — brak podkreślenia w nazwach eksportowanych funkcji:** `EXPORTED_FUNCTIONS` w emcc
  wymaga nazw C poprzedzonych podkreśleniem (`_fibonacci`, nie `fibonacci`) — sam moduł WASM eksportuje
  je już BEZ podkreślenia (patrz przepis 7: `func[2] <fibonacci> -> "fibonacci"`), więc kod
  wywołujący (JS, `wasmtime --invoke`) używa nazwy BEZ podkreślenia.
- **Pułapka — `wasmtime run --fuel`:** w wersji 49.0.1 zainstalowanej na serwerze flaga `--fuel` NIE
  istnieje bezpośrednio przy `wasmtime run` (`error: unexpected argument '--fuel' found`) — jeśli
  zadanie klienta wymaga twardego ograniczenia liczby wykonanych instrukcji (limit „paliwa"), sprawdź
  aktualne opcje przez `wasmtime run --help` na serwerze przed obiecaniem tej funkcji — składnia limitów
  zasobów zmieniała się między wersjami wasmtime (grupowane flagi `-W`/`--wasm` w części wydań);
  NIE zakładaj składni ze starszej dokumentacji bez sprawdzenia na miejscu.
- **Jakość studyjna (do zastosowań webowych):** dla modułu trafiającego na stronę WWW klienta zawsze:
  (a) kompiluj z `-O3` od razu (przepis 2, dużo skuteczniejsze niż `wasm-opt` na kodzie `-O0`),
  (b) dodatkowo przepuść przez `wasm-opt -Oz` jeśli priorytetem jest rozmiar pliku (czas ładowania
  strony) a nie szczytowa wydajność, (c) sprawdź finalne eksporty przez `wasm-objdump -x` (przepis 7)
  zanim oddasz plik klientowi — łatwo przypadkiem zostawić debugowe funkcje pomocnicze eksportowane
  publicznie.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`node`** (rejestr serwera) — moduł zbudowany w trybie przeglądarkowym (przepis 3, `liczby.js` +
  `liczby.wasm`) można od razu przetestować przez `node liczby.js` bez przeglądarki — dobry pierwszy
  test przed wysłaniem na prawdziwą stronę.
  **`vite`**/**`esbuild`** — jeśli moduł ma trafić do nowoczesnego bundlera frontendowego, sprawdź
  najpierw `wasm-objdump -x` na wyniku, żeby wiedzieć jakiego importu/eksportu spodziewa się kod JS.
- **`hyperfine`** (rejestr serwera) — pomiar rzeczywistej różnicy wydajności między wariantami
  `-O0`/`-O3`/`wasm-opt` uruchamianymi przez `wasmtime run --invoke`, gdy klient pyta o realne liczby
  wydajnościowe, nie tylko rozmiar pliku.
- **Weryfikacja wyniku:** zawsze uruchom finalny moduł przez `wasmtime run` (albo `--invoke` na
  konkretnej funkcji) i porównaj wynik z oczekiwanym/z wersją natywną (`gcc`/`cc` tego samego pliku
  `.c` uruchomioną bezpośrednio) — to najpewniejszy dowód, że optymalizacje (`-O3`, `wasm-opt`) nie
  zmieniły zachowania programu. `wasm-objdump -h` na WYNIKOWYM pliku po `wasm-opt` to szybki test, że
  plik nadal jest poprawnym modułem WASM (sparsuje się bez błędu).

## 8. Licencja

`emcc` (Emscripten) — **MIT** (fragmenty pochodzące z LLVM — Apache-2.0 WITH LLVM-exception, spójne z
MIT dla całości projektu). `wasm-opt` (Binaryen) — **Apache License 2.0**. `wasm-objdump`/`wasm2wat`/
`wat2wasm` (wabt — WebAssembly Binary Toolkit) — **Apache License 2.0**. `wasmtime` — **Apache License
2.0 WITH LLVM-exception**. Wszystkie cztery są w pełni permisywne — brak ograniczeń użycia
komercyjnego, brak wymogu udostępniania kodu klienta korzystającego z wygenerowanych modułów `.wasm`.

## 9. Materiały uzupełniające

`references/wasi-i-dodatkowe-uwagi.md` — dodatkowe testy WASI: zmienne środowiskowe przez
`wasmtime run --env` (potwierdzone, działa), dostęp do plików hosta przez `wasmtime run --dir`
(udokumentowana pułapka — prosty moduł `emcc -s STANDALONE_WASM` NIE uzyskuje dostępu przez zwykłe
`fopen()` bez dodatkowych flag budowania Emscriptena), argumenty wiersza poleceń do `main()` (działa
bez zastrzeżeń), oraz krótkie porównanie emcc vs wasi-sdk/clang dla czystych zadań CLI/WASI.
