---
name: cmake
description: "CMake 4.2.3 z ctest i cpack konfiguruje projekt C i C++ z CMakeLists.txt, generuje budowę Ninja albo Makefile poza drzewem źródeł, buduje, uruchamia testy (ctest), instaluje i pakuje (cpack); presety CMakePresets.json, compile_commands.json dla clangd i clang-tidy, typy budowy, wybór kompilatora, budowa krzyżowa plikiem narzędzi. Używaj zawsze, gdy projekt ma CMakeLists.txt albo pada „zbuduj projekt C/C++”, „uruchom ctest”, „Compatibility with CMake below 3.5 has been removed”, „compile_commands.json”, „zmień kompilator”. Samo wykonanie gotowej budowy to ninja albo make, Qt z .pro to qmake6."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0670
  program: cmake
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.2.3"
---

# cmake

Generator systemu budowy: czyta `CMakeLists.txt`, wykrywa kompilator i zależności, zapisuje
`CMakeCache.txt` i pliki generatora (`build.ninja`, `Makefile`). Sam nie kompiluje — robi to Ninja
albo make, wywoływane przez `cmake --build`. Towarzyszą mu `ctest` (testy) i `cpack` (paczki).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cmake` → `/usr/bin/cmake`; `ctest`, `cpack` w `/usr/bin` |
| wersja | `cmake version 4.2.3` |
| generatory | `Ninja` (zalecany, `ninja` 1.13.2), `Ninja Multi-Config`, `Unix Makefiles` (`make` 4.4.1) |
| kompilatory | `cc`/`gcc` 15.2.0 (domyślny), `clang` 21.1.8 |
| wspólne z | `ccache` (`CMAKE_C_COMPILER_LAUNCHER`), `mold` (`CMAKE_LINKER_TYPE=MOLD`) |

Kiedy co innego: wykonanie gotowego `build.ninja` — `ninja`; projekt z samym `Makefile` — `make`;
Qt z `.pro` — `qmake6`; Rust — `cargo`; Go — `go build`; jeden plik C — `clang` wprost;
WebAssembly — `emcmake cmake` z `emcc`; program Windows z ABI MSVC — plik narzędzi z
`msvc-pakiet-chromium`.

## Zasady pracy

1. Buduj zawsze poza źródłami: `cmake -S . -B build` (albo katalog w `$TMPDIR`). Pełny reset to
   `cmake --fresh …` albo nowy katalog budowy, nie kasowanie plików w źródłach.
2. Opcje `-D` działają przy konfiguracji i trafiają do `CMakeCache.txt`; zmiana kompilatora
   w istniejącym katalogu kasuje cache („You have changed variables that require your cache to be
   deleted”) i gubi wcześniejsze `-D` (np. `CMAKE_BUILD_TYPE`).
   Kompilator ustawiaj przy pierwszej konfiguracji albo z `--fresh`.
3. CMake 4 odrzuca `cmake_minimum_required` poniżej 3.5. Napraw projekt (`VERSION 3.16...4.2`) albo
   dla cudzego kodu dodaj `-DCMAKE_POLICY_VERSION_MINIMUM=3.5`.
4. Na współdzielonym serwerze podawaj `-j 4`–`-j 8` (`cmake --build build -j 8`), bo Ninja domyślnie
   zajmie wszystkie rdzenie.
5. `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` przy każdej konfiguracji — z `compile_commands.json`
   korzystają `clangd`, `clang-tidy`, `include-what-you-use`.
6. `cmake --install` bez `--prefix` celuje w `/usr/local` — zawsze podawaj prefiks w katalogu projektu.
7. Komunikat błędu wskazuje plik i wiersz `CMakeLists.txt` — czytaj go, zanim zaczniesz zgadywać.

## Przepisy

### Konfiguracja, budowa i testy

```bash przepis
cmake --version | head -1
cp -r "$SKILL_DIR/assets/kalkulator" . && cd kalkulator
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_EXPORT_COMPILE_COMMANDS=ON > /dev/null
cmake --build build -j 4 | tail -1
./build/kalk
ctest --test-dir build --output-on-failure | grep 'tests passed'
ls build/compile_commands.json
# oczekiwane: cmake version 4.2.3
# oczekiwane: Linking C executable kalk
# oczekiwane: 2+3=5
# oczekiwane: 100% tests passed
# oczekiwane: build/compile_commands.json
```

`ctest -R wzorzec` wybiera testy po nazwie, `-j 4` uruchamia równolegle, `--rerun-failed` powtarza
tylko nieudane.

### Instalacja i paczka

```bash przepis
cp -r "$SKILL_DIR/assets/kalkulator" . && cd kalkulator
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release > /dev/null && cmake --build build -j 4 > /dev/null
cmake --install build --prefix "$PWD/instalacja" | tail -1
(cd build && cpack) | grep -o 'kalkulator-1.2.0-Linux.tar.gz generated'
# oczekiwane: instalacja/bin/kalk
# oczekiwane: kalkulator-1.2.0-Linux.tar.gz generated
```

Reguły `install()` i `include(CPack)` są w `assets/kalkulator/CMakeLists.txt`; wersja paczki pochodzi
z `project(… VERSION 1.2.0)`. `cpack -G DEB` albo `-G ZIP` zmienia format.

### Presety

```bash przepis
cp -r "$SKILL_DIR/assets/kalkulator" . && cd kalkulator
cat > CMakePresets.json <<'JSON'
{"version": 6,
 "configurePresets": [{"name": "release", "generator": "Ninja", "binaryDir": "${sourceDir}/build-release",
   "cacheVariables": {"CMAKE_BUILD_TYPE": "Release", "CMAKE_EXPORT_COMPILE_COMMANDS": "ON"}}],
 "buildPresets": [{"name": "release", "configurePreset": "release", "jobs": 4}],
 "testPresets": [{"name": "release", "configurePreset": "release", "output": {"outputOnFailure": true}}]}
JSON
cmake --list-presets | grep -o '"release"'
cmake --preset release > /dev/null && cmake --build --preset release > /dev/null
ctest --preset release | grep 'tests passed'
# oczekiwane: "release"
# oczekiwane: 100% tests passed
```

Presety zapisują generator, katalog i opcje pod nazwą — cały zespół i CI budują jednym słowem.
`CMakeUserPresets.json` trzyma ustawienia lokalne, nie trafia do repozytorium.

### Stary projekt w CMake 4

```bash przepis
printf 'cmake_minimum_required(VERSION 2.8)\nproject(stary C)\nadd_executable(s s.c)\n' > CMakeLists.txt
echo 'int main(void){return 0;}' > s.c
cmake -S . -B b > log.txt 2>&1 || echo "kod=$?"
grep -o 'Compatibility with CMake < 3.5 has been removed from CMake.' log.txt
cmake -S . -B b2 -DCMAKE_POLICY_VERSION_MINIMUM=3.5 2>&1 | tail -1 | grep -o 'Build files have been written'
# oczekiwane: kod=1
# oczekiwane: Compatibility with CMake < 3.5 has been removed from CMake.
# oczekiwane: Build files have been written
```

### Zmiana kompilatora i `--fresh`

```bash przepis
cp -r "$SKILL_DIR/assets/kalkulator" . && cd kalkulator
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release > /dev/null
cmake -S . -B build -DCMAKE_C_COMPILER=clang > zmiana.log 2>&1 || true
grep -o 'You have changed variables that require your cache to be deleted' zmiana.log
cmake --fresh -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=clang | grep -o 'identification is Clang 21.1.8'
grep 'CMAKE_BUILD_TYPE:STRING' build/CMakeCache.txt
# oczekiwane: You have changed variables that require your cache to be deleted
# oczekiwane: identification is Clang 21.1.8
# oczekiwane: CMAKE_BUILD_TYPE:STRING=Release
```

`--fresh` konfiguruje od zera w tym samym katalogu z podanymi opcjami — bez resztek starego cache.

## Typy budowy i często używane zmienne

| Ustawienie | Znaczenie |
|---|---|
| `CMAKE_BUILD_TYPE=Debug\|Release\|RelWithDebInfo\|MinSizeRel` | `-g`; `-O3 -DNDEBUG`; `-O2 -g -DNDEBUG`; `-Os -DNDEBUG` (generatory jednokonfiguracyjne) |
| `-G "Ninja Multi-Config"` + `cmake --build build --config Release` | kilka konfiguracji w jednym katalogu |
| `CMAKE_C_COMPILER_LAUNCHER=ccache` | pamięć wyników kompilacji |
| `CMAKE_LINKER_TYPE=MOLD` | szybkie linkowanie (CMake ≥ 3.29) |
| `CMAKE_TOOLCHAIN_FILE=plik.cmake` | budowa krzyżowa (Windows, WebAssembly, ARM) |
| `CMAKE_INSTALL_PREFIX` / `--prefix` | katalog instalacji |
| `cmake -LH -N build` | lista zmiennych cache z opisami bez konfiguracji |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Compatibility with CMake < 3.5 has been removed` | stary `cmake_minimum_required` | `VERSION 3.16...4.2` albo `-DCMAKE_POLICY_VERSION_MINIMUM=3.5` |
| zmiana `-D` nie działa | wartość z `CMakeCache.txt` | `cmake --fresh …` albo nowy katalog |
| po zmianie kompilatora zniknął typ budowy | CMake skasował cache | kompilator przy pierwszej konfiguracji |
| pliki budowy w źródłach | `cmake .` w katalogu źródeł | `-S . -B build` |
| `No tests were found!!!` | brak `enable_testing()` albo zły `--test-dir` | dodaj `enable_testing()` przed `add_test` |
| `cmake --install` chce pisać do `/usr/local` | brak prefiksu | `--prefix "$PWD/instalacja"` |
| `cmake --build build -v \| head` kończy się `SIGPIPE` | `head` zamyka potok | zapisz do pliku, potem `head` |
| `Could not find package X` | brak pakietu deweloperskiego albo sieci dla `FetchContent` | `find_package` z bibliotek systemowych; zgłoś brak |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/kalkulator/CMakeLists.txt` | gdy potrzebujesz wzoru `CMakeLists.txt`: biblioteka, program, test `ctest`, reguła `install` i CPack |
| `assets/kalkulator/src/licz.h`, `assets/kalkulator/src/licz.c`, `assets/kalkulator/src/main.c` | źródła projektu wzorcowego (biblioteka `dodaj` i program wypisujący `2+3=5`) — do prób konfiguracji i testów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cmake` · danaco-id-0670 · plik `SKILL.md`
