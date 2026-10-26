---
skill: emcc
danaco-id: danaco-id-0700
program: emcc
plik: references/cmake-i-pakiety.md
temat: "Projekty wieloplikowe: emcmake, emmake, emconfigure, emar oraz pamięć bibliotek i porty"
---
# CMake, Make i pamięć bibliotek

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy budujesz projekt z `CMakeLists.txt`, `configure` albo `Makefile`, gdy
potrzebujesz zlib albo SDL2, albo gdy `emcc` zgłasza błąd pamięci bibliotek.

## Projekt CMake

```bash
emcmake cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
emmake cmake --build build -j4
```

`emcmake` wstrzykuje plik toolchain Emscriptena; `-j` ograniczaj do 4 wątków. Wynik ma rozszerzenie
`.js` lub `.html` zależnie od `CMAKE_EXECUTABLE_SUFFIX`; do `.wasm` samodzielnego dodaj
`-DCMAKE_EXE_LINKER_FLAGS="-sSTANDALONE_WASM"`.

## Autotools i Make

```bash
emconfigure ./configure --disable-shared
emmake make -j4
```

Biblioteki statyczne składaj `emar`, indeks `emranlib`. Bibliotek dzielonych Emscripten nie buduje
(`-sMAIN_MODULE` jest trybem eksperymentalnym).

## Pamięć bibliotek i porty

- Zamrożona pamięć (`FROZEN_CACHE`) w katalogu programu ma gotowe: libc, libc++, porty `-sUSE_ZLIB=1`,
  `-sUSE_SDL=2` i wariant `-flto`. Programu nie zapisuj ani nie odmrażaj.
- Brakujący wariant (np. `-sMEMORY64`): `emcc` i `em++` powtarzają polecenie z `EM_CACHE=$DANACO_KONTO/emscripten-cache`.
- `emcmake` i `emmake` nie powtarzają polecenia: ustaw `EM_CACHE` z góry, gdy budowa wymaga wariantu spoza programu.
- Własna `EM_CACHE` poza katalogiem programów (projekt, konto) działa dla wszystkich poleceń `em*`.
- `EM_CACHE` wskazująca na `/danaco-nexus/danaco-programs` jest ignorowana.
- `embuilder build zlib` buduje port do pamięci wskazanej przez `EM_CACHE`, nie do programu.

## Rozmiar wyniku

`emsize x.wasm` pokazuje rozmiary sekcji, `emstrip x.wasm` usuwa nazwy i debug, a końcowy krok
`wasm-opt -Oz` zmniejsza moduł dalej (zysk po `emcc -O3` to zwykle kilka procent).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `emcc` · danaco-id-0700 · plik `references/cmake-i-pakiety.md`
