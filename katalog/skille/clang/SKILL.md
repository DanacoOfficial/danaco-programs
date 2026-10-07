---
name: clang
description: "Clang/LLVM 21 jako narzędzie wykrywania błędów C/C++: zestaw ostrzeżeń (-Wall -Wextra -Wconversion) i utwardzanie binarki (FORTIFY, stack protector, RELRO — hardening-check), sanitizery ASan/LSan/UBSan/TSan z decyzją, który kiedy, fuzzing libFuzzer (sekundy na magiczne bajty) i AFL++ (pułapka apport: crash liczony jako hang), pokrycie source-based llvm-cov. Sięgaj przy „sprawdź ten kod C/C++ na błędy pamięci”, „wyciek pamięci”, „wyścig wątków”, „sfuzzuj parser C”, „ile kodu pokrywają testy C”, „utwardź binarkę”."
---

# clang — ostrzeżenia, sanitizery, fuzzing, pokrycie (C/C++)

## 1. Co wybrać do jakiego pytania

| Pytanie | Narzędzie | Koszt | Uwagi |
|---|---|---|---|
| Czy kod ma oczywiste błędy, zanim go uruchomię? | `-Wall -Wextra -Wconversion` + `clang --analyze` / clang-tidy | sekundy | zawsze, przy każdej kompilacji |
| Odczyt/zapis poza tablicą, use-after-free, double free, wycieki | ASan (+ LSan w zestawie) | ok. 2× wolniej | domyślny wybór do testów |
| Przepełnienie int ze znakiem, przesunięcia, nieprawidłowe rzutowania, indeks poza tablicą stałej wielkości | UBSan | mały | razem z ASan |
| Wyścigi danych między wątkami | TSan | 5–15× wolniej, osobna kompilacja | nie łączy się z ASan |
| Odczyt niezainicjalizowanej pamięci | MSan (tylko clang, cała zależność musi być instrumentowana) | duży | rzadko praktyczny; zamiennik: valgrind |
| Czy parser wytrzyma dowolne dane? | libFuzzer (funkcja) / AFL++ (cały program) | minuty–godziny | po ASan/UBSan |
| Których gałęzi testy nie dotykają? | `-fprofile-instr-generate -fcoverage-mapping` + `llvm-cov` | mały | regiony i gałęzie, nie tylko linie |

Wersje (01.10.2026): `clang 21.1.8`, `llvm-cov 21.1.8`, AFL++ (`afl-fuzz`, `afl-clang-fast`,
`afl-cmin`, `afl-tmin`, `afl-showmap`), `hardening-check`. GCC rozumie te same `-fsanitize=`
(poza MSan i libFuzzerem).

## 2. Ostrzeżenia i utwardzanie — przed jakimkolwiek testem

### Poziomy ostrzeżeń (sprawdzone 01.10.2026)

Plik z niezainicjalizowaną zmienną, `strlen` → `int`, `int` → `unsigned`, `strcpy` do bufora 8 B:

| Flagi | Zgłoszenia |
|---|---|
| (brak) | 0 |
| `-Wall -Wextra` | 1 (`-Wuninitialized`) |
| `-Wall -Wextra -Wconversion -Wshadow` | 3 (dochodzą `-Wshorten-64-to-32`, `-Wsign-conversion`) |
| `clang --analyze` | „2nd function call argument is an uninitialized value” — ścieżka do błędu |

`strcpy(buf, argv[0])` do bufora 8 B nie zgłosiło nic — to praca dla ASan albo FORTIFY.

Zestaw dla nowego kodu: `-Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror`. Dla starego:
`-Wall -Wextra` bez `-Werror`, liczba ostrzeżeń jako punkt odniesienia, który nie może rosnąć;
`-Wconversion` włączaj plikami (w starym kodzie daje setki zgłoszeń).

### Utwardzanie binarki wydania

```bash
clang -O2 -D_FORTIFY_SOURCE=3 -fstack-protector-strong -fstack-clash-protection -fcf-protection \
  -fPIE -pie -Wl,-z,relro,-z,now prog.c -o prog
hardening-check prog
```

Sprawdzone: bez flag „Stack protected: no”, „Fortify Source functions: no”, „Immediate binding: no”;
z flagami — wszystkie „yes”. `_FORTIFY_SOURCE` działa tylko z optymalizacją (`-O1` i wyżej).

## 3. Sanitizery

### Przepis: zestaw testowy pod ASan + UBSan

```bash
CFLAGS="-g -O1 -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=undefined"
clang $CFLAGS src/*.c tests/test_main.c -o testy
ASAN_OPTIONS=detect_leaks=1:abort_on_error=0 UBSAN_OPTIONS=print_stacktrace=1 ./testy; echo $?
```

Wyniki prób (01.10.2026):

- **ASan, odczyt za tablicą:** `heap-buffer-overflow … READ of size 4 … #0 in suma crash.c:5 …
  located 8 bytes after 36-byte region` — przyczyna i miejsce w jednym raporcie.
- **LSan (część ASan):** 3 × `malloc` bez `free` → `ERROR: LeakSanitizer: detected memory leaks …
  SUMMARY: 18 byte(s) leaked in 3 allocation(s)`, kod wyjścia 1. Działa przy `ptrace_scope=1`.
- **UBSan bez `-fno-sanitize-recover`:** raportuje `index 4 out of bounds for type 'int[4]'`,
  `signed integer overflow …`, **program działa dalej** i kończy kodem 223 (śmieci). Z flagą —
  zatrzymuje się na pierwszym błędzie, kod 1. W testach zawsze z flagą.

Zasady:

- Do zestawu testów — `-O1` (szybciej niż `-O0`, stosy nadal czytelne), `-fno-omit-frame-pointer`.
- TSan **osobną** kompilacją (`-fsanitize=thread`), nie z ASan. Raport pokazuje oba konfliktujące
  dostępy i miejsca utworzenia obu wątków; wyścig istnieje, nawet jeśli wynik programu „wychodzi”.
- Zależności bez instrumentacji: ASan i UBSan działają (sprawdzają tylko kod skompilowany z flagą),
  MSan daje wtedy fałszywe alarmy.
- `$?` po potoku to kod ostatniego polecenia: `./testy 2>&1 | head` zawsze daje 0 — używaj
  `${PIPESTATUS[0]}` albo zapisu do pliku.
- Raport sanitizera bez nazw funkcji: brak `llvm-symbolizer` w PATH albo `-g` — oba są na serwerze,
  więc przyczyną jest zwykle brak `-g`.

## 4. Fuzzing

### libFuzzer — funkcja biblioteczna (sprawdzone 01.10.2026)

```c
int LLVMFuzzerTestOneInput(const uint8_t *d, size_t n) {
  if (n >= 4 && d[0]=='F' && d[1]=='U' && d[2]=='Z' && d[3]=='Z') { __builtin_trap(); }
  return 0;
}
```

```bash
clang -fsanitize=fuzzer,address -g -O1 fuzz.c -o fz
mkdir -p korpus && nice -n 19 timeout 120 ./fz -max_total_time=60 -max_len=16 korpus
# ERROR: libFuzzer: deadly signal … Test unit written to ./crash-1326…   (0,32 s)
```

**Pułapka, która zmyliła wcześniejszą wersję tego skilla:** ten sam cel z „awarią” zapisaną jako
`int *c = 0; *c = 1;` przez 60 s i 66,8 mln wykonań nie znalazł niczego (pokrycie 4 krawędzie).
Zapis pod `NULL` to niezdefiniowane zachowanie — przy `-O1` kompilator usunął całą gałąź. Magiczne
bajty nie są problemem (libFuzzer śledzi porównania). W celach fuzzingu i testach sygnalizuj błąd
przez `abort()`, `assert()` albo `__builtin_trap()`, nigdy przez celowe UB.

Dobre praktyki: korpus startowy z prawdziwych plików; `-dict=plik` z kluczowymi słowami formatu;
`-max_len` do realnego rozmiaru; po crashu `./fz -minimize_crash=1 -runs=10000 crash-…`, test
regresyjny z bajtami crasha, poprawka, ponowny przebieg.

### AFL++ — cały program czytający stdin lub plik

```bash
afl-clang-fast -g prog.c -o prog_afl
mkdir -p we && echo abcd > we/1
AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1 AFL_SKIP_CPUFREQ=1 AFL_NO_UI=1 \
  nice -n 19 timeout 100 afl-fuzz -i we -o wy -V 60 -x slownik.dict -- ./prog_afl
grep -E 'saved_crashes|saved_hangs|execs_per_sec' wy/default/fuzzer_stats; ls wy/default/crashes
```

Warunki na danaco-nexus (sprawdzone 01.10.2026):

1. Bez `AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1` afl-fuzz odmawia startu: „Pipe at the beginning of
   'core_pattern'” (core idzie do apport; zmiana `core_pattern` to decyzja właściciela).
2. **Crash liczony jako zawieszenie:** zrzut do apport trwa dłużej niż limit czasu AFL, więc wejście
   `FUZZ…` trafiło do `hangs/`, a `saved_crashes` = 0. Z `-t 5000` crash jest rozpoznany, ale każde
   kolejne wejście zatrzymuje fuzzing na sekundy (707 wykonań w 40 s).
3. **Naprawa:** cel nie zrzuca core — na początku `main` `prctl(PR_SET_DUMPABLE, 0);`
   (`#include <sys/prctl.h>`). Wtedy: crash `sig:06` po 5 ms, 15 651 wykonań/s, `saved_hangs` = 0.
4. Słownik (`-x`, linia `magia="FUZZ"`) skraca szukanie słów kluczowych formatu z minut do
   milisekund; bez niego AFL++ (także z `-c` CMPLOG) w 150 s nie zgłosił crasha — przy tej samej
   pułapce apport z punktu 2.

Wybór: libFuzzer, gdy da się wydzielić funkcję (setki tysięcy–miliony wykonań/s w procesie); AFL++,
gdy fuzzujesz gotowy program albo nie chcesz pisać celu. Analiza: `afl-tmin` (minimalizacja
wejścia), `afl-cmin` (minimalizacja korpusu), `afl-showmap` (co pokrywa jedno wejście).

## 5. Pokrycie source-based

```bash
clang -fprofile-instr-generate -fcoverage-mapping -O0 -g src.c test.c -o testy
LLVM_PROFILE_FILE="testy-%p.profraw" ./testy
llvm-profdata merge -sparse testy-*.profraw -o testy.profdata
llvm-cov report ./testy -instr-profile=testy.profdata               # regiony, funkcje, linie, gałęzie
llvm-cov show ./testy -instr-profile=testy.profdata -show-branches=count | grep -B2 '\[True: 0'
llvm-cov export ./testy -instr-profile=testy.profdata -format=lcov > lcov.info
```

Sprawdzone 01.10.2026: `klas(x)` z trzema przypadkami, testy tylko dla `5` i `0` — **linie 100 %,
regiony 87,5 %, gałęzie 75 %**; `-show-branches=count` wskazuje `Branch (1:23): [True: 0, False: 2]`,
czyli nigdy niesprawdzony warunek `x < 0`. Linie ukryły nieprzetestowany przypadek. Progi
stawiaj na regionach lub gałęziach. `%p` w `LLVM_PROFILE_FILE` jest konieczne, gdy testy uruchamiają
wiele procesów — inaczej nadpisują jeden plik. Integracja z CMake/ctest i gcov/gcovr: skill
`pokrycie-testami-c-cpp`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| fuzzer „nic nie znajduje”, pokrycie stoi na kilku krawędziach | gałąź z celowym UB usunięta przez kompilator | `abort()`/`__builtin_trap()` |
| AFL++: „Pipe at the beginning of 'core_pattern'” | core idzie do apport | `AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1` |
| AFL++: crashe w `hangs/`, 0 w `crashes/` | apport spowalnia zakończenie procesu | `prctl(PR_SET_DUMPABLE, 0)` w celu |
| UBSan wypisuje błąd, a test „przechodzi” | domyślne odzyskiwanie | `-fno-sanitize-recover=undefined` |
| kod 0 mimo raportu ASan | `$?` z `head`/`tee` w potoku | `${PIPESTATUS[0]}` |
| `-fsanitize=address,thread` — błąd kompilacji | sanitizery się wykluczają | osobne kompilacje |
| FORTIFY „no” w hardening-check | brak optymalizacji | `-O2 -D_FORTIFY_SOURCE=3` |
| pokrycie nadpisane przez równoległe testy | stała nazwa `.profraw` | `LLVM_PROFILE_FILE=…-%p.profraw` |

## 7. Bramka przed oddaniem kodu C/C++

1. Kompilacja `-Wall -Wextra -Wconversion -Werror` (albo liczba ostrzeżeń nie rośnie).
2. Testy pod ASan+UBSan z `-fno-sanitize-recover=undefined` — kod 0, brak raportów LSan.
3. Kod wielowątkowy — testy pod TSan.
4. Parsery — fuzzing ≥ 5 min na cel, crashe zamienione w testy regresyjne.
5. Pokrycie regionów zmienionych plików ≥ ustalonego progu.
6. Wydanie — `hardening-check` bez „no”.

## 8. Łączenie z innymi programami

- `clang-narzedzia` — clang-tidy, clang-format, cppcheck, scan-build, bear (compile_commands.json).
- `debugery-natywne` — gdb na raporcie ASan (`break __asan_report_load4`), zrzuty core.
- `narzedzia-c-cpp` — ccache, mold, doxygen.
- `pokrycie-testami-c-cpp` — gcovr, progi pokrycia w CMake.
- `cargo-narzedzia-jakosci` — te same libFuzzer i llvm-cov dla Rusta.
- `sledzenie-i-profilowanie` — valgrind dla binarek bez źródeł.

Licencje: LLVM/Clang — Apache-2.0 z wyjątkami LLVM; AFL++ — Apache-2.0.
