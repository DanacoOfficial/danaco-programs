---
skill: x86-64-w64-mingw32-gcc
danaco-id: danaco-id-0918
program: x86_64-w64-mingw32-gcc
plik: references/cmake-i-zaleznosci.md
temat: "Plik toolchain CMake, Rust z celem GNU, ikony, wariant 32-bit, lista kontrolna programu dla Windows"
---

# CMake, zależności i lista kontrolna

## Kiedy czytać ten plik

Sięgnij tu, gdy projekt jest większy niż kilka plików (CMake), gdy budujesz Rust dla Windows z ABI
GNU, potrzebujesz ikony albo wersji 32-bit, albo przygotowujesz program do przekazania klientowi.

## Plik toolchain CMake

```cmake
set(CMAKE_SYSTEM_NAME Windows)
set(CMAKE_SYSTEM_PROCESSOR x86_64)
set(CMAKE_C_COMPILER x86_64-w64-mingw32-gcc)
set(CMAKE_CXX_COMPILER x86_64-w64-mingw32-g++)
set(CMAKE_RC_COMPILER x86_64-w64-mingw32-windres)
set(CMAKE_FIND_ROOT_PATH /danaco-nexus/danaco-programs/kod/mingw-w64/program/usr/x86_64-w64-mingw32)
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
```

```bash
cmake -B build-win -DCMAKE_TOOLCHAIN_FILE=toolchain-mingw64.cmake
cmake --build build-win
```

`PROGRAM NEVER` szuka narzędzi pomocniczych w systemie Linux, `LIBRARY/INCLUDE ONLY` — bibliotek
i nagłówków wyłącznie w drzewie Windows. Pomieszanie tych przestrzeni daje błędy „niewłaściwa
architektura biblioteki”. Statyczne biblioteki GCC w CMake:
`set(CMAKE_EXE_LINKER_FLAGS "-static -static-libgcc -static-libstdc++")`.

## Rust z ABI GNU

```bash
rustup target add x86_64-pc-windows-gnu
cargo build --release --target x86_64-pc-windows-gnu
```

Cargo użyje `x86_64-w64-mingw32-gcc` jako linkera. Biblioteki wymagające ABI MSVC buduj
`cargo-xwin`.

## Ikona aplikacji

```
1 ICON "ikona.ico"
```

Dopisz wiersz do pliku `.rc` (obok `VERSIONINFO`), skompiluj `windres` i dołącz `.o` do linkowania;
Eksplorator Windows pokaże ikonę pliku `.exe`.

## Wariant 32-bit

Te same polecenia z przedrostkiem `i686-w64-mingw32-` (`i686-w64-mingw32-gcc`, `-g++`, `-windres`)
dają `PE32 … Intel 80386`. Potrzebne tylko dla starych systemów albo wtyczek do programów 32-bit.

## Lista kontrolna programu dla Windows

1. `x86_64-w64-mingw32-objdump -p plik.exe | grep 'DLL Name'` — wyłącznie biblioteki systemowe
   (`KERNEL32`, `USER32`, `msvcrt` albo `ucrtbase`, `WS2_32`); własne DLL wymień w instalatorze.
2. Test pod Wine z kodem wyjścia i `WINEDEBUG=err+module` przy niejasnym błędzie.
3. Zasób wersji (`VERSIONINFO`) i ikona.
4. Podpis Authenticode (`osslsigncode sign`) — inaczej SmartScreen ostrzega użytkownika.
5. Instalator (`makensis` albo `wixl`) z testem instalacji i deinstalacji.
6. Ostateczna próba na prawdziwym Windows (`danaco-srodowisko windows`) — Wine bywa bardziej
   pobłażliwy niż system.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `x86-64-w64-mingw32-gcc` · danaco-id-0918 · plik `references/cmake-i-zaleznosci.md`
