---
skill: cffi-gen-src
danaco-id: danaco-id-0662
program: cffi-gen-src
plik: references/cffi-tryby-i-budowa.md
temat: "CFFI: tryby API i ABI, kolejność kroków budowy, integracja z meson i setuptools, porównanie z ctypes"
---

# Tryby CFFI i budowa wiązania

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz sposób połączenia Pythona z kodem C, integrujesz wygenerowane źródło z systemem budowy albo porównujesz CFFI z `ctypes`.

## Spis treści

1. Tryby CFFI
2. Kroki budowy
3. Integracja z meson i setuptools
4. Typowe definicje cdef
5. Dobór narzędzia

## 1. Tryby CFFI

| Tryb | Opis | Kiedy |
|---|---|---|
| API (kompilowany) | `set_source` z kodem C, kompilacja do modułu | struktury i makra z nagłówków, kontrola typów przez kompilator, szybkie wywołania |
| ABI (bez kompilacji) | `ffi.dlopen("biblioteka.so")` + `cdef` | szybkie wywołanie gotowej biblioteki bez kompilatora; ryzyko niezgodności układu struktur |

`cffi-gen-src` obsługuje tryb API: wynik to źródło z funkcją inicjującą `PyInit_<moduł>`, gotowe do kompilacji.

## 2. Kroki budowy

1. Skrypt budujący: `ffibuilder = cffi.FFI()`, `ffibuilder.cdef(deklaracje)`, `ffibuilder.set_source("_moduł", prolog_C)`.
2. `cffi-gen-src exec-python skrypt.py _moduł.c` albo `read-sources _moduł deklaracje.cdef prolog.c _moduł.c`.
3. Kompilacja: `gcc -shared -fPIC -O2 -I<nagłówki Pythona> _moduł.c -o _moduł<EXT_SUFFIX> [-l<biblioteka>]`.
   Nagłówki i końcówkę znajdziesz przez `sysconfig.get_path("include")` i `sysconfig.get_config_var("EXT_SUFFIX")`.
4. Użycie: `from _moduł import ffi, lib`; funkcje to `lib.nazwa(...)`, a struktury tworzy `ffi.new("struct s *")`.

## 3. Integracja z meson i setuptools

- meson: w `meson.build` generuj źródło regułą `custom_target` z poleceniem `cffi-gen-src exec-python budowa.py @OUTPUT@`,
  a wynik kompiluj jako `py.extension_module`. Dzięki temu budowa nie uruchamia skryptu przy każdej zmianie nieistotnej dla modułu.
- setuptools: pole `cffi_modules=["budowa.py:ffibuilder"]` w `setup.py` lub zapis w `pyproject.toml`; cffi sam uruchamia
  generowanie i kompilację.
- Wygenerowane źródło możesz zapisać w repozytorium (odtwarzalna budowa bez `cffi` w środowisku budującym), pamiętając
  o ponownym wygenerowaniu po zmianie `cdef` i o wersji cffi, z której pochodzi.

## 4. Typowe definicje cdef

| Potrzeba | Zapis |
|---|---|
| funkcja | `int dodaj_c(int a, int b);` |
| struktura | `typedef struct { int x; double y; } punkt;` |
| bufor wejściowy | `int suma(const int *dane, size_t n);` — z Pythona `ffi.new("int[]", [1, 2, 3])` |
| łańcuch | `size_t dlugosc(const char *s);` — z Pythona bajty `b"tekst"` |
| funkcja zwrotna | `typedef int (*wywolanie)(int);` oraz `@ffi.callback` |
| stała z nagłówka | `#define ROZMIAR ...` (wielokropek oznacza wartość z kompilatora) |

## 5. Dobór narzędzia

| Sytuacja | Narzędzie |
|---|---|
| wywołanie kilku funkcji gotowej biblioteki | `ctypes` (bez kompilatora) |
| wiązanie z nagłówkami, strukturami i makrami | CFFI w trybie API |
| owijanie Fortranu | `f2py` |
| przyspieszenie własnego kodu Pythona z adnotacjami typów | `mypyc` lub `nuitka` |
| rozszerzenie korzystające z C-API NumPy | `numpy-config --cflags` i kompilacja ręczna |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cffi-gen-src` · danaco-id-0662 · plik `references/cffi-tryby-i-budowa.md`
