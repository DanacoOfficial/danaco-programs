---
name: ninja
description: "Ninja 1.13.2 — szybki, niskopoziomowy system budowy wykonujący gotowy plik build.ninja, zwykle wygenerowany przez CMake (-G Ninja, także „Ninja Multi-Config”) albo Meson; domyślnie równolegle (-j 34 na tym serwerze), przebudowuje tylko to, co się zmieniło, śledzi nagłówki (deps = gcc) i zmiany flag kompilatora. Użyj, gdy pada „zbuduj projekt CMake/Meson”, „przebuduj tylko zmienione pliki”, „dlaczego wszystko się przebudowuje” (-d explain), „pokaż wszystkie błędy kompilacji naraz” (-k 0), „budowa zajmuje wszystkie rdzenie” (-j, -l, pule), „compile_commands.json z build.ninja” (-t compdb, dla clang-tidy/clangd), „graf zależności budowy” (-t graph), „najwolniejsze kroki budowy” (.ninja_log). Nie jest generatorem: projekt bez build.ninja → cmake albo meson; Rust → cargo; Go → go build; proste zadania projektu → just/make."
---

# ninja — szybki system budowy niskiego poziomu

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Ninja wykonuje plan budowy zapisany w `build.ninja`: listę reguł (`rule`) i kroków (`build wynik: reguła
wejścia`). Nie ma wzorców, warunków ani funkcji jak `make` — plik ma być **generowany maszynowo**
(CMake, Meson), a Ninja ma go wykonać jak najszybciej: równolegle, z minimalnym narzutem i z dokładną
wiedzą, co się zmieniło. Sprawdzone na tym serwerze:

- przy braku zmian odpowiada w milisekundach (`hyperfine`: 4,2 ms na 3000 celów, `make` 5,8 ms);
- przebudowuje po zmianie **nagłówka** (zależności z depfile trzyma w `.ninja_deps`) i po zmianie
  **linii polecenia** (np. `-O2` → `-O0 -g`: `command line changed for build/main.o`) — `make` tego
  drugiego sam nie wykrywa;
- ma 16 podnarzędzi (`-t`) do czytania cudzej budowy bez czytania `CMakeLists.txt`;
- od 1.13 jest klientem jobservera GNU Make (FIFO), więc zagnieżdżony w `make -jN` nie przekracza
  wspólnej puli zadań.

Kiedy sięgać:
- projekt ma `CMakeLists.txt` lub `meson.build` — konfiguracja z `-G Ninja` / `meson setup`, potem
  `ninja -C <katalog budowy>`;
- trzeba zrozumieć, co i dlaczego buduje się w cudzym projekcie (`-t targets`, `-t query`,
  `-d explain`, `-t graph`);
- trzeba `compile_commands.json` dla `clang-tidy`, `clangd`, `include-what-you-use`;
- budowa ma nie zająć całego współdzielonego serwera (`-j`, `-l`, pule, `nice`).

Kiedy NIE — i czym to zrobić na tym serwerze:

| Sytuacja | Zamiast `ninja` | Dlaczego |
|---|---|---|
| projekt C/C++ bez systemu budowy | `cmake` (skill `cmake`) albo `meson` → one wygenerują `build.ninja` | ręczny `build.ninja` wymaga wypisania każdego pliku |
| kilka poleceń projektu (lint, testy, wdrożenie) | `just` (`/danaco-nexus/danaco-programs/bin/just`), `make` (skill `make`) | czytelne dla człowieka, bez generatora |
| Rust | `cargo` (skille `cargo-*`) | własny system budowy i cache |
| Go | `go build` | własny cache `GOCACHE=/danaco-nexus/danaco-cache/go-build` |
| Node, Python | `pnpm`/`npm`, `uv` | Ninja nie występuje w tych ekosystemach (poza budową rozszerzeń natywnych) |
| wielojęzyczne monorepo z hermetyczną budową | `bazelisk` (skill `bazelisk`) | inny model: sandbox, zdalny cache |
| projekt Zig | `zig build` (skill `zig`) | własny system budowy |
| projekt qmake (Qt) | `qmake6` (skill `qmake6`) generuje Makefile, nie `build.ninja`; Qt 6 z CMake → `-G Ninja` | — |
| lint/testy Pythona, JS, Go, Rusta dotknięte zmianą | `bramka` | Ninja nie zna testów; `bramka` nie buduje C/C++ (rozdz. 6) |

## 2. Ścieżki na serwerze

| Element | Wartość (sprawdzone 29.09.2026) |
|---|---|
| Polecenie w PATH | `/usr/bin/ninja` (także `/bin/ninja`), pakiet systemowy `ninja-build 1.13.2-1` |
| Nakładka w `/danaco-nexus/danaco-programs/bin` | brak — nie jest potrzebna, program nie pisze do `~` |
| Wersja | `ninja --version` → `1.13.2` |
| Druga kopia (poza PATH) | `/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/ninja` — pakiet pip `ninja 1.13.2`, wersja `1.13.2.git.kitware.jobserver-pipe-1`; jedyna różnica funkcjonalna: obsługuje też jobserver „pipe” (przepis 18) |
| Podręcznik lokalny | `/usr/share/doc/ninja-build/manual.html` (pełny opis składni, podnarzędzi, `NINJA_STATUS`, jobservera) |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, `"polecenie": "ninja"`, dział `kod` |
| Wywołanie z rejestru | `cmake -S . -B build -G Ninja && ninja -C build -j 8` |
| Rdzenie serwera | `nproc` = 32; domyślne `-j` Ninja = 34 (rdzenie + 2, widać w `ninja --help`) |

Programy, z którymi Ninja pracuje (wszystkie w PATH): `cmake 4.2.3` (+ `ctest`), `meson 1.10.1` (znajduje
`/usr/bin/ninja`), `gcc 15.2.0`, `clang 21.1.8`, `clang-tidy`/`clangd` (LLVM 21.1.8), `mold 2.42.1`,
`ccache 4.12.3`, `dot` (Graphviz 14.1.2), `make 4.4.1`, `bear`, `include-what-you-use`, `lefthook 2.1.14`,
`watchexec`, `hyperfine`. `sccache`, `samurai`, `muon`, `gn` — **nie ma** na serwerze.

## 3. Pliki tymczasowe, stan budowy i cache

Ninja nie ma własnego katalogu cache. Zapisuje tylko w katalogu budowy:

| Plik | Rola | Uwagi |
|---|---|---|
| `.ninja_log` | historia kroków: start, koniec (ms), mtime, wynik, hash polecenia | nagłówek `# ninja log v7`; rośnie, porządkuje `-t recompact`; służy do wykrycia zmiany polecenia i do pomiaru czasu kroków (przepis 17) |
| `.ninja_deps` | zależności nagłówkowe zebrane z depfile (`deps = gcc`) | `-t deps` pokazuje zawartość; bez niego zmiana nagłówka nie wywoła przebudowy |
| `*.d` (depfile) | wynik `-MD -MF` kompilatora | przy `deps = gcc` kasowany po wczytaniu; zostawia `-d keepdepfile` |
| `*.rsp` | pliki odpowiedzi (`rspfile`) | kasowane po sukcesie; zostawia `-d keeprsp` |

Gdzie umieszczać katalog budowy:
- **zawsze poza drzewem źródeł**, w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`:
  `cmake -S . -B "$TMPDIR/budowa-<projekt>" -G Ninja`. Pliki nieużywane od 2 dni usuwa
  `systemd-tmpfiles` — to w porządku, katalog budowy odtwarza się jednym poleceniem;
- nigdy w `~` (od 29.09.2026 konto nie założy tam katalogu) ani jako `build/` w repozytorium;
- katalog budowy CMake zawiera ścieżki bezwzględne (`CMakeCache.txt`) — **nie kopiuj go ani nie
  przenoś**, tylko skonfiguruj od nowa (skutek kopii: przepis-błąd w rozdz. 8).

Cache kompilacji: `ccache` na tym serwerze trzyma dane w `$XDG_CACHE_HOME/ccache`
(dla admina `/danaco-nexus/danaco-cache/konta/admin/xdg/ccache`, limit `max_size = 500.0 MB` z
`~/.config/ccache/ccache.conf`); `ccache -p | grep cache_dir` pokazuje ścieżkę dla bieżącego konta.

## 4. Przegląd opcji, podnarzędzi i składni `build.ninja`

### Opcje główne

| Opcja | Znaczenie |
|---|---|
| `ninja [cele…]` | buduje cele; bez celów — `default` z pliku, a gdy go brak, wszystkie cele-korzenie |
| `-C DIR` | przejdź do DIR przed czymkolwiek (drukuje `ninja: Entering directory …`) |
| `-f PLIK` | inny plik niż `build.ninja` (np. `build-Release.ninja` w Multi-Config) |
| `-j N` | N równoległych zadań; `0` = bez limitu; domyślnie 34; jawne `-j` **wyłącza** jobserver |
| `-k N` | kontynuuj, aż N zadań zawiedzie; `0` = bez limitu (domyślnie 1) |
| `-l N` | nie startuj nowych zadań, gdy średnie obciążenie > N (jedno zadanie zawsze biegnie) |
| `-n` | sucha próba: wypisuje kroki, nic nie uruchamia |
| `-v` / `--quiet` | pełne linie poleceń / bez paska postępu (tylko wyjście poleceń) |
| `-d stats\|explain\|keepdepfile\|keeprsp` | diagnostyka; można łączyć: `-d explain -d stats` |
| `-w phonycycle=err\|warn` | jedyna flaga ostrzeżeń w 1.13 (`-w list`); duplikaty wyjść są zawsze błędem |
| `-t NARZĘDZIE` | podnarzędzie; kończy opcje główne — dalsze flagi idą do narzędzia |

Zmienne środowiska: `NINJA_STATUS` (format paska; domyślnie `"[%f/%t] "`; m.in. `%f` ukończone,
`%t` wszystkie, `%p` procent, `%r` biegnące, `%u` pozostałe, `%e` sekundy, `%E` ETA, `%w`/`%W` w
`mm:ss`) oraz `MAKEFLAGS` (jobserver, przepis 18).

### Podnarzędzia `-t`

| Narzędzie | Do czego | Przykład |
|---|---|---|
| `targets` | cele: `depth N` (domyślnie 1, `0` = wszystkie), `rule R`, `all` | `ninja -t targets all` |
| `rules` | lista reguł (`-d` z opisami) | `ninja -t rules` |
| `query` | wejścia i wyjścia jednego pliku | `ninja -t query build/main.o` |
| `inputs` | wszystkie wejścia celów (`-d` kolejność zależności, `-0`, `-E`) | `ninja -t inputs program` |
| `multi-inputs` | pary cel→wejście dla wielu celów | `ninja -t multi-inputs a b` |
| `commands` | pełne polecenia potrzebne do celu (`-s` tylko ostatni krok) | `ninja -t commands program` |
| `deps` | zależności z `.ninja_deps` | `ninja -t deps` |
| `missingdeps` | cele zależne od pliku generowanego bez zależności od generatora | `ninja -t missingdeps` |
| `graph` | graf w DOT dla Graphviz | `ninja -t graph cel \| dot -Tsvg -o graf.svg` |
| `compdb` | baza `compile_commands.json` (opcjonalnie tylko wskazane reguły; `-x` rozwija `@rsp`) | `ninja -t compdb cc` |
| `compdb-targets` | baza tylko dla kroków potrzebnych do celów | `ninja -t compdb-targets kalk` |
| `clean` | usuń wyniki (`-g` także wyniki generatora, `-r` według reguł) | `ninja -t clean -r link` |
| `cleandead` | usuń wyniki, których plik już nie produkuje | `ninja -t cleandead` |
| `recompact` | odchudź `.ninja_log`/`.ninja_deps` | `ninja -t recompact` |
| `restat` | odśwież zapisane mtime w `.ninja_log` | `ninja -t restat` |
| `browse` | przeglądarka grafu — serwer HTTP w Pythonie (domyślnie port 8000) | na współdzielonym serwerze używaj `graph` |

### Składnia `build.ninja` w pigułce

```ninja
ninja_required_version = 1.10        # sprawdzane od razu przy parsowaniu
builddir = build                     # tu trafią .ninja_log i .ninja_deps
cflags = -O2 -Wall                   # zmienna najwyższego poziomu

rule cc                              # wcięcie = zmienne reguły; PUSTA LINIA kończy blok
  command = cc $cflags -MD -MF $out.d -c $in -o $out
  depfile = $out.d
  deps = gcc                         # wczytaj depfile do .ninja_deps (msvc: deps = msvc)
  description = CC $out              # to widać w pasku zamiast pełnego polecenia

build wyj.o | wyj.map: cc wej.c | ukryte.h || generowany.h |@ walidacja
#     jawne | niejawne wyjścia : reguła jawne | niejawne || tylko-kolejność |@ walidacje
build all: phony program             # alias
default program                      # cel domyślny
include wspolne.ninja                # ten sam zakres zmiennych
subninja modul/build.ninja           # nowy zakres zmiennych
```

Zmienne reguły warte znania: `restat = 1` (sprawdź, czy wynik się zmienił, przepis 11),
`generator = 1` (reguła regenerująca sam `build.ninja` — nie przebudowuje się po zmianie linii
polecenia, `-t clean` jej nie czyści bez `-g`), `pool = nazwa`/`console` (przepis 12),
`rspfile`/`rspfile_content` (przepis 13), `dyndep` (zależności dynamiczne, np. moduły Fortranu i C++20
— zwykle generuje je CMake). W poleceniu `$$` to dosłowny `$`, `$in`/`$out` — listy plików.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Przepisy 1–3 i 8–14 uruchamiaj w `mkdir -p "$TMPDIR/ninja-proba" && cd "$TMPDIR/ninja-proba"` (przepisy 6, 11,
13 i 18 najlepiej w osobnych podkatalogach — mają własne `build.ninja`). Pliki powstają z heredoc,
więc każdy przepis da się powtórzyć od zera.

### Przepis 1. Pierwszy `build.ninja` ze śledzeniem nagłówków

```bash
mkdir -p src
printf '#pragma once\nint dodaj(int a, int b);\n' > src/licz.h
printf '#include "licz.h"\nint dodaj(int a, int b) { return a + b; }\n' > src/licz.c
printf '#include <stdio.h>\n#include "licz.h"\nint main(void) { printf("2+3=%%d\\n", dodaj(2, 3)); return 0; }\n' > src/main.c
cat > build.ninja <<'EOF'
ninja_required_version = 1.10
builddir = build
cflags = -O2 -Wall -Isrc

rule cc
  command = cc $cflags -MD -MF $out.d -c $in -o $out
  depfile = $out.d
  deps = gcc
  description = CC $out

rule link
  command = cc $in -o $out
  description = LINK $out

build build/licz.o: cc src/licz.c
build build/main.o: cc src/main.c
build build/program: link build/main.o build/licz.o
default build/program
EOF
ninja && ./build/program
# [1/3] CC build/licz.o
# [2/3] CC build/main.o
# [3/3] LINK build/program
# 2+3=5
ninja; echo "kod=$?"          # ninja: no work to do.  kod=0
ls -a build                   # .ninja_deps .ninja_log licz.o main.o program
```

Nagłówka `licz.h` nie ma w żadnej linii `build` — Ninja wie o nim z depfile (`ninja -t deps` pokazał
3 zależności dla `licz.o` i 31 dla `main.o`, łącznie z nagłówkami systemowymi).

### Przepis 2. Sucha próba przed dużą budową

```bash
touch src/licz.h
ninja -n                      # [1/3] CC build/licz.o  [2/3] CC build/main.o  [3/3] LINK build/program
```

`-n` pokazuje zasięg zmiany bez kompilowania. W dużym projekcie: `ninja -C "$B" -n | tail -1`
zdradza liczbę kroków (`[N/N]`), zanim zajmiesz serwer na długo.

### Przepis 3. „Dlaczego to się przebudowuje?” — `-d explain`

```bash
touch src/licz.h
ninja -d explain
# ninja explain: output build/licz.o older than most recent input src/licz.h (…)
# ninja explain: output build/main.o older than most recent input src/licz.h (…)
# ninja explain: build/main.o is dirty
sed -i 's/^cflags = -O2 -Wall -Isrc/cflags = -O0 -g -Wall -Isrc/' build.ninja
ninja -d explain | head -2
# ninja explain: command line changed for build/licz.o
```

Typowe powody w wyjściu: „older than most recent input” (zmieniony plik), „command line changed”
(inne flagi, kompilator, definicje), „is dirty” (propagacja od zależności), „recorded mtime … older”
(krok z `restat`). Gdy po każdym `ninja` coś się buduje ponownie, `-d explain` wskaże plik, który
ciągle jest „nowszy” (np. generator zapisujący plik za każdym razem — naprawa: przepis 11).

### Przepis 4. CMake + Ninja, katalog budowy w `$TMPDIR`, testy `ctest`

```bash
mkdir -p "$TMPDIR/kalk/src" && cd "$TMPDIR/kalk"
cp "$TMPDIR/ninja-proba/src/"*.[ch] src/          # pliki z przepisu 1
cat > CMakeLists.txt <<'EOF'
cmake_minimum_required(VERSION 3.20)
project(kalkulator C)
enable_testing()
add_library(licz src/licz.c)
target_include_directories(licz PUBLIC src)
add_executable(kalk src/main.c)
target_link_libraries(kalk PRIVATE licz)
add_test(NAME dodawanie COMMAND kalk)
set_tests_properties(dodawanie PROPERTIES PASS_REGULAR_EXPRESSION "2\\+3=5")
EOF
B="$TMPDIR/budowa-kalk"
cmake -S . -B "$B" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
ninja -C "$B"
# [1/4] Building C object CMakeFiles/licz.dir/src/licz.c.o … [4/4] Linking C executable kalk
ctest --test-dir "$B" --output-on-failure   # 100% tests passed, 0 tests failed out of 1
```

Po zmianie `CMakeLists.txt` wystarczy znowu `ninja -C "$B"` — pierwszym krokiem jest
`[0/1] Re-running CMake...`. Zamiast `-G Ninja` można ustawić `CMAKE_GENERATOR=Ninja` (sprawdzone:
`CMAKE_GENERATOR:INTERNAL=Ninja` w `CMakeCache.txt`). `cmake --build "$B" -j 4 -- -d explain` przekazuje
flagi po `--` do Ninja. CMake tworzy też cele `test`, `edit_cache`, `rebuild_cache` (`ninja -C "$B" test`).

### Przepis 5. Meson + Ninja

```bash
cat > meson.build <<'EOF'
project('kalk', 'c', default_options: ['warning_level=2'])
exe = executable('kalk', 'main.c', 'licz.c')
test('dodawanie', exe)
EOF
meson setup "$TMPDIR/budowa-kalk-meson"       # … Found ninja-1.13.2 at /usr/bin/ninja
ninja -C "$TMPDIR/budowa-kalk-meson"          # [3/3] Linking target kalk
meson test -C "$TMPDIR/budowa-kalk-meson"     # Ok: 1  Fail: 0
```

Meson zawsze tworzy `compile_commands.json` w katalogu budowy — bez dodatkowych opcji.

### Przepis 6. Wszystkie błędy kompilacji w jednym przebiegu

```bash
printf 'int a(void) { return brak_a; }\n' > a.c
printf 'int b(void) { return brak_b; }\n' > b.c
printf 'int c(void) { return 3; }\n' > c.c
printf 'rule cc\n  command = cc -c $in -o $out\nbuild a.o: cc a.c\nbuild b.o: cc b.c\nbuild c.o: cc c.c\n' > build.ninja
ninja -j1        # FAILED: [code=1] a.o … ninja: build stopped: subcommand failed.   (kod 1, b.o nie próbowane)
ninja -j1 -k 0   # FAILED a.o, FAILED b.o, [3/3] c.o zbudowany
                 # ninja: build stopped: cannot make progress due to previous errors.
```

Domyślne `-k 1` zatrzymuje się na pierwszym błędzie. `-k 0` zbiera wszystkie niezależne błędy — przy
poprawianiu po refaktoryzacji oszczędza wiele cykli „popraw jeden, czekaj na kolejny”.

### Przepis 7. Budowa, która nie zajmie całego serwera

```bash
nice -n 10 ninja -C "$B" -j 8 -l 24
```

Pomiar na 4 krokach `sleep 0.3` + 4 „linkowaniach” `sleep 0.3`: bez ograniczeń `-j 8` 0,61 s;
z pulą linkowania `depth = 1` 1,51 s; `-j 1` 2,43 s; `-l 0.5` przy obciążeniu serwera ok. 12,5 — 2,44 s
(Ninja startuje wtedy tylko jedno zadanie naraz). Na tym serwerze średnie obciążenie bywało 12–20,
więc `-l` trzeba dobrać powyżej bieżącej wartości (`cat /proc/loadavg`), inaczej budowa zdegraduje się
do jednego wątku. Rozsądny start: `-j 8`–`-j 16` i `-l 24` (32 rdzenie).

### Przepis 8. `compile_commands.json` dla `clang-tidy` i `clangd`

```bash
ninja -t compdb cc > compile_commands.json     # tylko reguła cc → 2 wpisy (bez linkowania)
ninja -t compdb | python3 -c 'import json,sys; print(len(json.load(sys.stdin)))'   # 3 — z linkowaniem
cat > src/uwaga.c <<'EOF'
#include <string.h>
void kopiuj(char *cel, const char *zrodlo) { strcpy(cel, zrodlo); }
int zaokraglij(double x) { int w = x; return w; }
EOF
clang-tidy -p . src/uwaga.c --checks='-*,bugprone-*,clang-analyzer-security.insecureAPI.strcpy' -- -Isrc
# uwaga.c:2:46: warning: Call to function 'strcpy' is insecure … [clang-analyzer-security.insecureAPI.strcpy]
# uwaga.c:3:36: warning: narrowing conversion from 'double' to 'int' [bugprone-narrowing-conversions]
```

W projekcie CMake lepiej `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` (przepis 4): `-t compdb` bez nazw reguł
dodaje też kroki linkowania, a `-t compdb-targets kalk` — wpisy dla plików `.o`. Nazwy reguł CMake
(`C_COMPILER__kalk_unscanned_Release`) pokazuje `ninja -t rules`. `clang-tidy -p KATALOG` szuka
`compile_commands.json` w KATALOGU. `clangd` szuka bazy w katalogach nadrzędnych pliku źródłowego,
więc budowy w `$TMPDIR` nie znajdzie (sprawdzone `clangd --check=src/main.c`: `Failed to find compilation
database`, tryb zastępczy bez flag projektu). Naprawa — plik `.clangd` w katalogu projektu:
`printf 'CompileFlags:\n  CompilationDatabase: %s\n' "$B" > .clangd` (potem: `Loaded compilation database
from …/compile_commands.json`).

### Przepis 9. Orientacja w cudzej budowie

```bash
ninja -C "$B" -t targets depth 1     # cele-korzenie
ninja -C "$B" -t targets all | head  # każdy cel z regułą, np. kalk: C_EXECUTABLE_LINKER__kalk_Release
ninja -t targets rule cc             # co buduje reguła cc: build/licz.o, build/main.o
ninja -t query build/main.o          # input: cc  src/main.c   outputs: build/program
ninja -t inputs build/program        # build/licz.o build/main.o src/licz.c src/main.c
ninja -t commands build/program      # 3 pełne polecenia w kolejności wykonania
ninja -t commands -s build/program   # tylko ostatni krok: cc build/main.o build/licz.o -o build/program
ninja -t rules -d                    # reguły z opisami: cc: CC ${out}
ninja -C "$B" -t multi-inputs kalk liblicz.a   # pary „cel<TAB>wejście”
```

`-t commands CEL > kroki.sh` daje skrypt odtwarzający budowę jednego celu bez Ninja — przydatne przy
zgłaszaniu błędu kompilatora.

### Przepis 10. Graf zależności jako obraz

```bash
ninja -t graph build/program > graf.dot
dot -Tsvg graf.dot -o graf.svg       # 4163 B dla 3 kroków
```

Na dużym projekcie graf całości jest nieczytelny — podawaj konkretny cel. Zamiast `-t browse`
(serwer HTTP na porcie 8000, otwiera przeglądarkę) na współdzielonym serwerze używaj `graph`.

### Przepis 11. Generowany nagłówek i `restat = 1`

```bash
cat > gen.sh <<'EOF'
#!/bin/sh
nowa="#define WERSJA \"$(cat wersja.txt)\""
[ -f wersja.h ] && [ "$(cat wersja.h)" = "$nowa" ] && exit 0   # nie zapisuj, gdy bez zmian
printf '%s\n' "$nowa" > wersja.h
EOF
chmod +x gen.sh; echo 1.0 > wersja.txt
printf '#include <stdio.h>\n#include "wersja.h"\nint main(void){ puts(WERSJA); return 0; }\n' > main.c
cat > build.ninja <<'EOF'
rule gen
  command = ./gen.sh
  restat = 1
  description = GEN $out
rule cc
  command = cc -MD -MF $out.d -I. -c $in -o $out
  depfile = $out.d
  deps = gcc
  description = CC $out
rule link
  command = cc $in -o $out
  description = LINK $out
build wersja.h: gen wersja.txt | gen.sh
build main.o: cc main.c || wersja.h
build program: link main.o
EOF
ninja && ./program                  # GEN, CC, LINK → 1.0
echo 1.1 > wersja.txt; ninja        # GEN, CC, LINK → 1.1
```

`|| wersja.h` (tylko kolejność) gwarantuje, że nagłówek powstanie przed pierwszą kompilacją; potem
zmianę treści wykrywa depfile. `restat = 1` sprawdzono na łańcuchu jawnym (`build x.txt: nic
zrodlo.txt`, polecenie `true`; `build y.txt: kopia x.txt`): po `touch zrodlo.txt` bez `restat`
Ninja przebudował `y.txt` („x.txt is dirty”), z `restat = 1` — zatrzymał się na `[1/2] NIC x.txt`.

### Przepis 12. Pule: szeregowe linkowanie i dostęp do terminala

```ninja
pool link_pool
  depth = 1
rule link
  command = …
  pool = link_pool
```

Pula ogranicza liczbę jednoczesnych kroków danego rodzaju niezależnie od `-j` — typowo linkowanie
dużych programów C++ (dużo RAM) albo kroki korzystające z jednej licencji/urządzenia. Pomiar w przepisie
7: `-j 8` + pula `depth = 1` → linkowania szły po kolei (1,51 s zamiast 0,61 s). Wbudowana pula
`console` (głębokość 1) daje krokowi bezpośredni dostęp do stdout/stdin Ninja (postęp testów, pytania);
w sesji bez terminala `test -t 1` i tak zwraca „nie” — konsola ma sens tylko w terminalu.
W CMake: `set_property(GLOBAL PROPERTY JOB_POOLS link=2)` i `CMAKE_JOB_POOL_LINK=link`.

### Przepis 13. Długie listy plików: `rspfile`

```bash
for i in 1 2 3 4 5; do echo "int f$i(void){return $i;}" > f$i.c; done
cat > build.ninja <<'EOF'
rule cc
  command = cc -c $in -o $out
rule ar
  command = rm -f $out && ar crs $out @$out.rsp
  rspfile = $out.rsp
  rspfile_content = $in
  description = AR $out
build f1.o: cc f1.c
build f2.o: cc f2.c
build f3.o: cc f3.c
build f4.o: cc f4.c
build f5.o: cc f5.c
build libf.a: ar f1.o f2.o f3.o f4.o f5.o
EOF
ninja -d keeprsp && cat libf.a.rsp && ar t libf.a   # f1.o … f5.o
```

Plik odpowiedzi omija limit długości linii poleceń przy tysiącach plików. Bez `-d keeprsp` znika po
sukcesie; `ninja -t compdb -x` rozwija `@plik.rsp` w bazie poleceń.

### Przepis 14. Sprzątanie bez utraty konfiguracji

```bash
ninja -t clean                 # Cleaning... N files. — build.ninja, źródła i logi zostają
ninja -t clean -r link         # tylko wyniki reguły link
# po usunięciu celu z build.ninja:
ninja -t cleandead             # Cleaning... 1 files. (stary.txt)
ninja -t recompact             # .ninja_log 115 → 64 B
```

Usunięcie `.ninja_log`/`.ninja_deps` wymusza pełną przebudowę i gubi historię — nie kasuj ich zamiast
`-t clean`. W CMake `ninja -t clean` nie usuwa `CMakeCache.txt`; pełny reset to nowy katalog budowy.

### Przepis 15. `ccache` i `mold` w budowie CMake/Ninja

```bash
B2="$TMPDIR/budowa-kalk-ccache"
CMAKE_GENERATOR=Ninja cmake -S . -B "$B2" -DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_LINKER_TYPE=MOLD
ninja -C "$B2" -v | grep ccache       # [1/4] ccache /usr/bin/cc … -c …/licz.c
ninja -C "$B2" -t clean; ccache -z; ninja -C "$B2"
ccache -s | grep -E 'Hits|Misses'     # Hits: 2 / 2 (100.0%)
readelf -p .comment "$B2/kalk" | grep mold   # mold 2.42.1 (compatible with GNU ld)
```

`ccache` odzyskuje wyniki po `clean`, zmianie gałęzi i w nowych katalogach budowy; `mold` skraca
linkowanie. `CMAKE_LINKER_TYPE` wymaga CMake ≥ 3.29 (tu 4.2.3).

### Przepis 16. Wiele konfiguracji w jednym katalogu: „Ninja Multi-Config”

```bash
B3="$TMPDIR/budowa-kalk-multi"
cmake -S . -B "$B3" -G "Ninja Multi-Config"
ls "$B3"/*.ninja     # build.ninja build-Debug.ninja build-Release.ninja build-RelWithDebInfo.ninja
ninja -C "$B3" -f build-Release.ninja kalk         # → Release/kalk
cmake --build "$B3" --config RelWithDebInfo        # → RelWithDebInfo/kalk
ninja -C "$B3"                                     # domyślnie Debug/kalk
```

Cele z przyrostkiem konfiguracji (`kalk:Release`) działają dopiero z `-DCMAKE_CROSS_CONFIGS=all`
— bez tego `ninja: error: unknown target 'kalk:Release'`.

### Przepis 17. Najwolniejsze kroki z `.ninja_log`

```bash
awk 'NR>1 {t[$4]=$2-$1} END {for (o in t) printf "%7d ms  %s\n", t[o], o}' "$B/.ninja_log" | sort -rn | head
```

Kolumny logu v7: start i koniec (ms od początku budowy), mtime, plik wyniku, hash polecenia. Tablica
`t[$4]` zostawia ostatni pomiar każdego wyniku (log zawiera też wpisy z wcześniejszych budów). To
pierwszy krok przed optymalizacją: pojedynczy wolny plik (np. wielki nagłówek szablonów) zwykle
waży więcej niż zmiana `-j`.

### Przepis 18. Ninja pod `make -jN` (jobserver)

```bash
mkdir -p sub
{ echo 'rule s'; echo '  command = sleep 1 && touch $out'; for i in 1 2 3 4 5 6; do echo "build s$i: s"; done; } > sub/build.ninja
printf 'all:\n\t+ninja -C sub --quiet\n' > Makefile      # BEZ -j przy ninja
ninja -C sub -t clean; time make -s -j2                   # ≈3,0 s: 6×1 s po 2 naraz
ninja -C sub -t clean; time make -s -j2 --jobserver-style=pipe
# ninja: warning: Ignoring jobserver: Pipe-based protocol is not supported! … ≈1,0 s (6 naraz)
```

Pomiar: `/usr/bin/ninja` respektuje jobserver FIFO (domyślny w make 4.4.1) — 3,0 s; styl `pipe`
ignoruje z ostrzeżeniem — 1,0 s. Kopia pip z `python-dokumenty` (`…jobserver-pipe-1`) respektuje oba
style (3,0 s i 3,0 s). Jawne `-j N` przy `ninja` wyłącza jobserver. `+` przed poleceniem w Makefile
przekazuje jobserver dalej.

### Przepis 19. Czytelny postęp w logach i CI

```bash
NINJA_STATUS='[%f/%t %p %es] ' ninja -k 0
# [1/3  33% 0.006s] cc -c a.c -o a.o
# [3/3 100% 0.011s] cc -c c.c -o c.o
ninja --quiet          # bez paska — tylko wyjście poleceń (np. ostrzeżenia kompilatora)
```

W długich budowach `%E` lub `%W` pokazuje ETA (od 1.12).

### Przepis 20. Hak `lefthook`: budowa, testy i `clang-tidy` przed commitem

```yaml
# lefthook.yml w repozytorium
pre-commit:
  piped: true          # kolejno; błąd przerywa następne kroki
  jobs:
    - name: budowa-i-testy
      glob: "*.{c,h,txt}"
      run: >-
        cmake -S . -B "$TMPDIR/budowa-kalk" -G Ninja -DCMAKE_EXPORT_COMPILE_COMMANDS=ON >/dev/null &&
        nice -n 10 ninja -C "$TMPDIR/budowa-kalk" -j 8 &&
        ctest --test-dir "$TMPDIR/budowa-kalk" --output-on-failure
    - name: clang-tidy
      glob: "*.c"
      run: clang-tidy -p "$TMPDIR/budowa-kalk" --quiet --checks='-*,bugprone-*' {staged_files}
```

Sprawdzone `lefthook run pre-commit`: przy poprawnym kodzie `✔️ budowa-i-testy`, `✔️ clang-tidy`;
po dopisaniu `return brak;` — `FAILED: … licz.c.o`, `🥊 budowa-i-testy`, `clang-tidy (skip) broken pipe`,
kod 1. Pierwsza wersja haka (bez `piped: true` i bez `CMAKE_EXPORT_COMPILE_COMMANDS=ON`) dała w kroku
`clang-tidy` „Could not auto-detect compilation database” i analizę bez flag projektu.

## 6. Integracja z innymi programami serwera

| Program | Jak łączyć z Ninja |
|---|---|
| `cmake` / `ctest` | `cmake -S . -B "$B" -G Ninja` → `ninja -C "$B"` → `ctest --test-dir "$B"` (przepis 4); skill `cmake` |
| `meson` | `meson setup "$B"` wybiera Ninja sam; `meson test -C "$B"` (przepis 5) |
| `ccache`, `mold` | `-DCMAKE_C_COMPILER_LAUNCHER=ccache`, `-DCMAKE_LINKER_TYPE=MOLD` (przepis 15) |
| `clang-tidy`, `clangd`, `include-what-you-use` | przez `compile_commands.json` (przepis 8); skille `clang-narzedzia`, `narzedzia-c-cpp` |
| `bear` | zbędny przy Ninja (`-t compdb`); potrzebny tylko dla budowy `make` |
| `dot` | `ninja -t graph CEL \| dot -Tsvg` (przepis 10) |
| `lefthook`, `pre-commit` | hak z budową i testami (przepis 20); skille `lefthook`, `pre-commit` |
| `watchexec` 2.7.3 | pętla edycja–budowa: `watchexec -e c,h --postpone -- ninja -C "$B"` (sprawdzone: po `touch licz.c` — `[1/3] Building …`, `[Command was successful]`) |
| `hyperfine` | pomiar budowy: `hyperfine --prepare 'ninja -C "$B" -t clean' 'ninja -C "$B"'` |
| pokrycie testami | skill `pokrycie-testami-c-cpp` (flagi `--coverage` w CMake, budowa nadal przez Ninja) |
| `make` | nadrzędny Makefile wołający `+ninja` bez `-j` (przepis 18) |

**`bramka`** obsługuje Pythona, JS/TS, Go i Rusta (`--jezyk python|js|go|rust`). W projekcie C/C++ kończy
się kodem 2: `bramka: nie rozpoznano typu projektu w …` (sprawdzone na projekcie z przepisu 4). Bramką
dla C/C++ jest więc hak z przepisu 20: `ninja` (kompilacja z `-Wall`), `ctest` (testy) i `clang-tidy`
(lint). W repozytorium mieszanym (np. rozszerzenie C do Pythona) `bramka` sprawdzi część Pythona,
a część natywną buduj osobno przez `ninja`. Rust ma własną bramkę (`cargo`), nie przez Ninja.

## 7. Wydajność

Pomiary na tym serwerze (`hyperfine`, 3000 kroków `touch`):

| Scenariusz | ninja | make 4.4.1 |
|---|---|---|
| brak zmian | 4,2 ms ± 0,9 | 5,8 ms ± 1,3 |
| pełna budowa `-j 8` | 634 ms ± 6 | 1,096 s ± 0,012 |
| parsowanie `build.ninja` (`-d stats`) | 0,9 ms | — |

Wnioski i zasady:
- Na małych projektach różnica Ninja/make jest pomijalna — zysk Ninja to poprawność (nagłówki, zmiany
  flag) i skala. Prawdziwy czas budowy to kompilator i linker.
- `-j` domyślnie 34 (32 rdzenie + 2). Serwer jest współdzielony (obciążenie 12–20) — ustawiaj `-j 8`–16
  i `-l` powyżej bieżącego obciążenia, a długie budowy uruchamiaj z `nice -n 10`.
- `ccache` (przepis 15) daje największy zysk przy powtarzanych czystych budowach i przełączaniu gałęzi;
  `mold` — przy dużych programach, gdzie dominuje linkowanie.
- Pula linkowania (`depth = 1`–2) chroni pamięć przy równoległym linkowaniu dużych celów.
- `.ninja_log` pokazuje najwolniejsze kroki (przepis 17); `ninja -d stats` — koszt samego Ninja
  (parsowanie, `stat` plików, wczytanie logów).
- `-k 0` nie przyspiesza budowy, ale skraca cykl poprawiania błędów.
- Budowa w `$TMPDIR` (ten sam system plików co cache) nie spowalnia; unikaj katalogów budowy na
  zamontowanych zasobach sieciowych — `stat` każdego pliku to podstawa pracy Ninja.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw (dosłownie) | Przyczyna | Naprawa |
|---|---|---|
| `ninja: error: loading 'build.ninja': No such file or directory` | katalog nieskonfigurowany albo zły `-C` | `cmake -S . -B "$B" -G Ninja` / `meson setup "$B"`, potem `ninja -C "$B"` |
| `ninja: error: build.ninja:9: unexpected indent` | pusta linia w środku bloku `rule` (kończy blok) albo wcięta linia poza blokiem | usuń pustą linię; `sed '/wzorzec/d'` zamiast zastępowania pustym tekstem |
| `ninja: error: dup.ninja:5: multiple rules generate a.txt` | dwa kroki `build` z tym samym wynikiem | jeden krok na wynik; w 1.13 to zawsze błąd (dawnego `-w dupbuild` nie ma) |
| `ninja: error: dependency cycle: a -> b -> a` | cykl zależności | usuń jedną krawędź; sprawdź `-t query` obu plików |
| `ninja: error: could not determine root nodes of build graph` | każdy cel jest w cyklu albo `phony` wskazuje sam siebie (`phony target 'wszystko' names itself as an input`) | dodaj `default`, usuń samoodwołanie; `-w phonycycle=err` robi z ostrzeżenia błąd |
| `ninja: error: 'brak.txt', needed by 'a', missing and no known rule to make it` | brak pliku źródłowego lub brak reguły dla pliku generowanego | przywróć plik lub dodaj krok generujący |
| `ninja: error: unknown target 'X'` | literówka, cel innej konfiguracji (`kalk:Release`) | `ninja -t targets all \| grep X`; Multi-Config: `-f build-Release.ninja` lub `CMAKE_CROSS_CONFIGS=all` |
| `FAILED: [code=1] a.o` + `build stopped: subcommand failed` | błąd kompilatora (kod wyjścia Ninja 1) | czytaj komunikat pod `FAILED`; wszystkie naraz: `-k 0` |
| `ninja: error: manifest 'build.ninja' still dirty after 100 tries, perhaps system time is not set` | skopiowany/przeniesiony katalog budowy CMake — regeneracja pisze do starego miejsca | nie kopiuj katalogu budowy; nowy `cmake -S . -B nowy` |
| przy każdym `ninja` ten sam krok się powtarza | generator zawsze zapisuje wynik, wynik starszy od wejścia, zegar | `-d explain`; w generatorze zapis tylko przy zmianie + `restat = 1` |
| po zmianie nagłówka nic się nie przebudowuje | reguła bez `depfile`/`deps` (ręczny `build.ninja`) | dodaj `-MD -MF $out.d`, `depfile = $out.d`, `deps = gcc`; `ninja -t deps` potwierdzi |
| wszystko się przebudowuje po zmianie jednej flagi | Ninja porównuje hash polecenia („command line changed”) | tak ma być; `ccache` zamortyzuje koszt |
| `ninja: warning: Ignoring jobserver: Pipe-based protocol is not supported!` | nadrzędny `make` w stylu pipe | `make --jobserver-style=fifo` (domyślny w 4.4) albo kopia pip z `python-dokumenty` |
| budowa pod `make -j2` i tak zajmuje wszystkie rdzenie | przy `ninja` podano `-j N` albo brak `+` w Makefile | wywołuj `+ninja` bez `-j` |
| `clang-tidy`: `Could not auto-detect compilation database` | brak `compile_commands.json` w `-p KATALOG` | `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` lub `ninja -t compdb cc > …`; w haku `piped: true` |
| budowa bardzo wolna, serwer przeciążony | domyślne `-j 34` przy obciążeniu 12–20 | `nice -n 10 ninja -j 8 -l 24`; pule dla linkowania |
| po usunięciu nagłówka błąd kompilatora `fatal error: licz.h: Nie ma takiego pliku` | kod nadal go dołącza — Ninja sam radzi sobie z usuniętym plikiem z `.ninja_deps` i przebudowuje | popraw `#include`; nie kasuj `.ninja_deps` |

## 9. Checklista

- [ ] Projekt ma generator (`CMakeLists.txt`, `meson.build`)? Najpierw konfiguracja, potem `ninja`.
- [ ] Katalog budowy poza drzewem, w `$TMPDIR/budowa-<projekt>`, nie w `~` i nie w repozytorium.
- [ ] `ninja -C "$B" -n | tail -1` — zasięg zmiany przed długą budową.
- [ ] `-j 8`–16, `-l` powyżej bieżącego obciążenia, `nice -n 10` dla długich budów.
- [ ] Błędy: `-k 0`, a przy zagadkowej przebudowie `-d explain`.
- [ ] `compile_commands.json` wygenerowany (CMake: `CMAKE_EXPORT_COMPILE_COMMANDS=ON`) przed `clang-tidy`/`clangd`.
- [ ] Testy: `ctest --test-dir "$B" --output-on-failure` / `meson test -C "$B"`.
- [ ] Ręczny `build.ninja`: `ninja_required_version`, `builddir`, `depfile` + `deps = gcc`, `description`, `default`.
- [ ] Generatory plików: zapis tylko przy zmianie + `restat = 1`; nagłówki generowane jako `||`.
- [ ] Sprzątanie: `-t clean` / `-t cleandead`, nie kasowanie `.ninja_*`.
- [ ] Pod `make`: `+ninja` bez `-j`, jobserver FIFO.
- [ ] Hak przed commitem: budowa + testy + `clang-tidy`, `piped: true` (przepis 20).

## 10. Ścieżka nauki

1. **Podstawy (30 min).** Przepis 1 i 2: reguła, krok, `$in`/`$out`, `default`, „no work to do”.
   Zmień `licz.h`, obejrzyj `ninja -t deps` — zrozum, skąd Ninja wie o nagłówkach.
2. **Codzienna praca z generatorem.** Przepisy 4 i 5: `cmake -G Ninja` / `meson setup` z katalogiem
   w `$TMPDIR`, `ctest`, automatyczne ponowne uruchomienie CMake po zmianie `CMakeLists.txt`.
3. **Diagnoza.** Przepisy 3, 6, 9, 10: `-d explain`, `-k 0`, `-t targets/query/inputs/commands`, graf.
   Ćwiczenie: w cudzym projekcie CMake znajdź, która reguła buduje wybrany `.o` i jakie ma flagi.
4. **Narzędzia wokół.** Przepis 8 i 20: `compile_commands.json`, `clang-tidy`, hak `lefthook`.
5. **Współdzielony serwer i wydajność.** Przepisy 7, 12, 15, 17, 19: `-j`/`-l`/`nice`, pule,
   `ccache`, `mold`, pomiar z `.ninja_log`, `NINJA_STATUS`.
6. **Zaawansowane.** Przepisy 11, 13, 16, 18: `restat`, pliki generowane i `||`, `rspfile`,
   Multi-Config, jobserver. Następnie w podręczniku `/usr/share/doc/ninja-build/manual.html`:
   „Evaluation and scoping” (`include` vs `subninja`), „Validations” (`|@`), „Dynamic Dependencies”
   (`dyndep`, moduły Fortranu/C++20) — to wiedza potrzebna przy pisaniu własnego generatora
   `build.ninja` (np. skryptu Pythona), a nie przy zwykłej budowie projektów CMake/Meson.

## 11. Licencja

Ninja — Apache 2.0 (`/usr/share/doc/ninja-build/copyright`; pakiet pip: `License-Expression:
Apache-2.0`). Wolne użycie, także komercyjne. Program nie łączy się z siecią i nie używa modeli AI.
