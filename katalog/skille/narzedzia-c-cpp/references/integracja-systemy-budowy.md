# Integracja z systemami budowy i ściągawka tagów doxygen

## CMake: ccache + mold w jednej konfiguracji

```cmake
# CMakeLists.txt albo -D w wierszu polecen cmake
find_program(CCACHE_PROGRAM ccache)
if(CCACHE_PROGRAM)
  set(CMAKE_C_COMPILER_LAUNCHER "${CCACHE_PROGRAM}")
  set(CMAKE_CXX_COMPILER_LAUNCHER "${CCACHE_PROGRAM}")
endif()

find_program(MOLD_PROGRAM mold)
if(MOLD_PROGRAM)
  add_link_options(-fuse-ld=mold)
endif()
```

Wywołanie: `cmake -B build -G Ninja && cmake --build build`. Ten wzorzec wykrywa oba narzędzia
automatycznie i włącza je tylko, gdy są dostępne — bezpieczne do trzymania w repozytorium wspólnym
z projektami, które mogą być budowane też na maszynach bez `ccache`/`mold`.

## Meson: te same dwa narzędzia

```
meson setup build -Dc_link_args=-fuse-ld=mold -Dcpp_link_args=-fuse-ld=mold
export CC="ccache gcc"
export CXX="ccache g++"
meson setup build
```

Meson honoruje zmienne `CC`/`CXX` ustawione **przed** `meson setup` (zapisuje je w konfiguracji
buildu) — w przeciwieństwie do CMake nie ma dedykowanej opcji `_LAUNCHER`, trzeba opakować
kompilator przez zmienną środowiskową.

## Rust/Cargo: mold jako linker

```
# ~/.cargo/config.toml albo .cargo/config.toml w projekcie
[target.x86_64-unknown-linux-gnu]
linker = "clang"
rustflags = ["-C", "link-arg=-fuse-ld=mold"]
```

Rust nie ma wbudowanego mechanizmu ccache dla własnego kompilatora (`rustc` ma swój przyrostowy
system budowy, `incremental = true` w `Cargo.toml`), ale `mold` jako linker działa identycznie jak
dla C/C++ — istotne przyspieszenie przy dużych projektach z wieloma zależnościami (`cargo build`
w trybie release z LTO potrafi mieć bardzo długą fazę linkowania, którą `mold` skraca najbardziej).

## Doxygen — ściągawka najczęstszych tagów w komentarzach

```c
/**
 * \brief Jednozdaniowy opis funkcji (widoczny w liście funkcji).
 *
 * Dłuższy opis, może obejmować wiele akapitów, z przykładami użycia
 * i kontekstem biznesowym.
 *
 * \param nazwa_parametru Opis parametru — co reprezentuje, jednostki, zakres.
 * \param[out] wynik Parametr wyjściowy (przekazywany przez wskaźnik/referencję).
 * \return Co zwraca funkcja, w tym znaczenie wartości specjalnych (np. -1 = błąd).
 * \throws typ_wyjatku Kiedy funkcja rzuca wyjątek (C++).
 * \note Dodatkowa uwaga, np. o wątkowym bezpieczeństwie.
 * \warning Ostrzeżenie o pułapce (np. przejęcie własności wskaźnika).
 * \see inna_funkcja() Odnośnik do powiązanej funkcji w wygenerowanej dokumentacji.
 * \deprecated Zamiennik i powód wycofania.
 */
int przyklad(int nazwa_parametru, int *wynik);

/** \file nazwa_pliku.h
 *  \brief Opis modułu/pliku (wymagane, żeby plik w ogóle pojawił się w dokumentacji
 *         plikowej, nie tylko w indeksie funkcji).
 */

/** \defgroup nazwa_grupy Czytelna nazwa grupy
 *  \brief Grupowanie powiązanych funkcji/klas w jedną sekcję dokumentacji
 *         (np. wszystkie funkcje jednego podsystemu).
 *  @{
 */
/* ... funkcje należące do grupy ... */
/** @} */
```

## Doxygen: generowanie XML do dalszej integracji (Breathe + Sphinx)

Gdy projekt ma mieszaną dokumentację C++/Python i docelowo ma trafić do jednego, spójnego serwisu
dokumentacji (np. wspólnego z resztą materiałów Danaco), ustaw w `Doxyfile`:

```
GENERATE_XML = YES
GENERATE_HTML = NO
XML_OUTPUT = xml
```

Wynikowy katalog `xml/` jest przeznaczony do wczytania przez rozszerzenie Breathe w projekcie
Sphinx (ekosystem Pythona) — pozwala trzymać jedną spójną stronę dokumentacji z sekcjami C++
(wygenerowanymi przez doxygen+Breathe) i Pythona (natywnie przez Sphinx) bez dwóch osobnych,
niespójnych stylistycznie serwisów.

## Diagnoza: czy ccache faktycznie trafia w cache w danym projekcie

```
export CCACHE_DEBUG=1
export CCACHE_DEBUGDIR=./ccache-debug
ccache gcc -c plik.c -o plik.o
ls ccache-debug/
```

Katalog debugowania zawiera szczegółowy log decyzji ccache dla każdego wywołania — przydatny, gdy
procent trafień w realnym projekcie jest niespodziewanie niski (typowe przyczyny: znaczniki czasu
w makrach `__DATE__`/`__TIME__` w kodzie źródłowym unieważniające hash za każdym razem, ścieżki
bezwzględne w komunikatach błędów kompilatora różniące się między środowiskami, albo brak
`CCACHE_BASEDIR` ustawionego przy budowach z różnych katalogów tego samego repozytorium).
