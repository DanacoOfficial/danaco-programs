---
name: python-rozszerzenia-natywne
description: "Cztery narzędzia do łączenia Pythona z kodem natywnym (C/Fortran) i przyspieszania go kompilacją — `f2py` (owija podprogramy Fortranu jako moduł Pythona, kompiluje przez gfortran), `mypyc` (kompiluje otypowany kod Pythona do rozszerzenia C, realne przyspieszenie bez zmiany ani jednej linii logiki), `cffi-gen-src` (generuje kod źródłowy C wiążący Pythona z biblioteką C z definicji CFFI), `numpy-config` (wypisuje ścieżki nagłówków/flagi kompilacji NumPy, potrzebne przy budowaniu własnych rozszerzeń C korzystających z tablic NumPy). Sięgaj po ten skill, gdy trzeba: przyspieszyć wąskie gardło czystego Pythona (rekurencja, pętle numeryczne) bez przepisywania na inny język, użyć istniejącej biblioteki/podprogramu Fortranu z Pythona, wygenerować gotowy kod C dla własnego wiązania CFFI, albo skompilować własne rozszerzenie C korzystające z C-API NumPy."
---

# python-rozszerzenia-natywne — f2py, mypyc, cffi-gen-src, numpy-config

## 1. Do czego służy i kiedy sięgać

Cztery narzędzia łączy jeden temat: **przejście z czystego Pythona do kodu natywnego** (C/Fortran) —
każde robi to inaczej i do innego celu. `f2py` i `numpy-config` żyją w środowisku `srodowiska/wiedza`
(część dystrybucji NumPy), `mypyc` i `cffi-gen-src` w `srodowiska/narzedzia` — różne venv, ale ten sam
temat funkcjonalny, stąd wspólna paczka zamiast czterech osobnych, cienkich skilli.

**Cztery narzędzia w skrócie:**

| Polecenie | Co robi | Wejście → wyjście |
|---|---|---|
| `f2py` | owija istniejący kod Fortranu jako moduł Pythona | `.f90`/`.f` → moduł `.so` importowalny w Pythonie |
| `mypyc` | kompiluje **już istniejący** otypowany kod Python do C | `.py` z adnotacjami typów → `.so` z tym samym API |
| `cffi-gen-src` | generuje kod źródłowy C dla wiązania CFFI | skrypt Pythona definiujący `FFI()` → plik `.c` |
| `numpy-config` | wypisuje flagi kompilacji/ścieżki NumPy | (bez wejścia) → ścieżki nagłówków/pkg-config |

**Mocne strony:**
- **`mypyc` przyspiesza kod bez przepisywania go na inny język** — potwierdzone testem: rekurencyjne
  Fibonacci `fib(30)` **15,7×** szybciej po kompilacji niż w czystym CPython, ta sama definicja funkcji,
  jedyna zmiana to adnotacje typów (które i tak warto mieć z innych powodów — czytelność, `mypy`).
- **`f2py` daje dostęp do dekad istniejącego, sprawdzonego kodu numerycznego Fortranu** (LAPACK, BLAS,
  własne biblioteki naukowe klienta) bez przepisywania algorytmu — Fortran wciąż dominuje w starszych
  bibliotekach obliczeniowych (fizyka, inżynieria, meteorologia).
- **`cffi-gen-src` rozdziela generowanie kodu C od jego kompilacji** — przydatne w potoku budowania, gdy
  chcesz wygenerować źródło raz i zacommitować je do repozytorium (odtwarzalna kompilacja bez zależności
  od `cffi` w środowisku budującym), zamiast generować kod C przy każdym `pip install`.
- **`numpy-config` daje dokładne ścieżki bez zgadywania** — przy pisaniu własnego rozszerzenia C
  korzystającego z `numpy/arrayobject.h`, zamiast szukać ręcznie w `site-packages`.

**Kiedy NIE używać i czym zastąpić:**
- **Przyspieszenie kodu, który spędza większość czasu w wywołaniach bibliotek (NumPy/PyTorch), nie w
  czystej pętli Pythona** — `mypyc` niewiele pomoże, bo i tak większość czasu idzie w skompilowany już
  kod C tych bibliotek; profiluj najpierw (`cProfile`), żeby wiedzieć, czy wąskie gardło to w ogóle
  interpreter Pythona.
- **Pisanie nowego kodu numerycznego od zera z myślą o maksymalnej wydajności** — rozważ od razu Rust
  (`cargo`/`rustc`, PyO3) albo `numba` (JIT, poza tą partią) zamiast Fortranu przez `f2py`, jeśli nie ma
  już istniejącego kodu Fortranu do owinięcia.
- **Proste wiązanie z małą biblioteką C bez potrzeby generowania osobnego pliku źródłowego** — `ctypes`
  (biblioteka standardowa Pythona, zero dodatkowych narzędzi) często wystarcza zamiast pełnego CFFI +
  `cffi-gen-src`, jeśli interfejs C jest prosty (kilka funkcji, proste typy).
- **Kompilacja pakietu innej osoby, który już ma `setup.py`/`pyproject.toml` z `mypyc`/CFFI skonfigurowane**
  — użyj zwykłego `pip install .`/`uv pip install .` (poza zakresem tego środowiska, ale to właściwa
  droga) zamiast ręcznego wywoływania tych czterech poleceń osobno.

**Zamienniki na serwerze:** `cargo`/`rustc` (Rust jako alternatywa dla natywnego rozszerzenia, inny
język, ten sam cel), `gcc`/`cmake` (kompilacja C/C++ od zera, gdy nie ma gotowego generatora wiązania),
`basedpyright`/`mypy` (adnotacje typów wymagane przez `mypyc` i tak warto mieć niezależnie, patrz skill
`basedpyright`).

## 2. Uruchamianie na serwerze Nexusa

```
/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/f2py
/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/numpy-config
/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/mypyc
/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/cffi-gen-src
```

Wersje sprawdzone na tym serwerze (2026-09-28): `numpy-config` → **NumPy 2.5.3**; `f2py` → generuje pliki
z komentarzem `auto-generated with f2py (version:2.5.3)` (ten sam numer co NumPy, bo `f2py` to część
dystrybucji NumPy); `mypyc`/`cffi-gen-src` → sprawdzaj `python3 -c "import mypyc; print(mypyc.
__version__)"` odpowiednio (obie biblioteki nie eksponują prostego `--version` na poziomie CLI).

**Kompilator obecny na serwerze:** `gfortran` pod `/usr/bin/gfortran` (potwierdzone `which gfortran`) —
`f2py -c` **działa w pełni**, kompiluje i linkuje bez dodatkowej konfiguracji. `mypyc`/`cffi-gen-src`
korzystają z systemowego `cc` (kompilator C) — również obecny i sprawny (potwierdzone testem, sekcja 4).

Wszystkie cztery operacje to kompilacja — CPU, sekundy, nie modele AI. `nice`/`ionice`/`timeout` z zasad
dla ciężkich programów nie są konieczne dla pojedynczych, małych plików źródłowych jak w przepisach
niżej; przy kompilacji dużego, wieloplikowego rozszerzenia rozważ jednak `timeout` jako zabezpieczenie
(kompilacja C bywa czasochłonna na współdzielonym CPU).

## 3. Przegląd opcji istotnych w praktyce

### `f2py`
- `f2py -c PLIK.f90 -m NAZWA_MODULU` — kompiluje i buduje **od razu** gotowy moduł `.so` (backend
  automatycznie `meson`, bo `distutils` usunięto z Pythona 3.12+ — narzędzie samo to wykrywa i
  przełącza, wypisując o tym informację).
- `f2py PLIK.f90 -m NAZWA -h sygnatura.pyf --overwrite-signature` — generuje **tylko** plik sygnatury
  `.pyf` (opis interfejsu) bez kompilacji — do ręcznej edycji przed kompilacją (np. zmiana nazw
  argumentów widocznych w Pythonie, dodanie dokumentacji).
- Adnotacje `intent(in)`/`intent(out)`/`intent(inout)` w kodzie Fortranu (albo w pliku `.pyf`) sterują,
  które argumenty trafiają do sygnatury wywołania w Pythonie, a które są zwracane jako wynik.

### `mypyc`
- `mypyc PLIK.py [PLIK2.py...]` — kompiluje wskazane pliki do rozszerzeń `.so`, **w miejscu** (buduje
  przez `setup.py build_ext` wewnętrznie, zostawia `build/` i plik `.so` w katalogu bieżącym).
- Wymaga adnotacji typów na funkcjach/zmiennych — im pełniejsze typowanie, tym więcej optymalizacji
  `mypyc` może zastosować (brak typu na zmiennej lokalnej nadal skompiluje się, ale wolniej niż w pełni
  otypowany kod).
- Skompilowany moduł **zastępuje** czysty plik `.py` przy imporcie o tej samej nazwie — `import
  typowany` po kompilacji ładuje `.so`, nie `.py` (Python preferuje rozszerzenia binarne nad czystym
  źródłem tej samej nazwy modułu).

### `cffi-gen-src`
- `cffi-gen-src exec-python SKRYPT.py WYJSCIE.c [--ffi-var NAZWA]` — wykonuje wskazany skrypt Pythona
  (musi definiować obiekt `cffi.FFI()`, domyślnie pod zmienną `ffibuilder`), wyciąga z niego definicję
  (`cdef`/`set_source`) i zapisuje gotowy kod C do pliku.
- `cffi-gen-src read-sources ...` — wariant czytający definicję `cdef` i preludium C z osobnych plików
  zamiast wykonywać cały skrypt Pythona (bezpieczniejsze, gdy nie chcesz uruchamiać dowolnego kodu tylko
  po to, żeby wygenerować wiązanie).
- Wygenerowany plik `.c` to pełne źródło rozszerzenia CPython (z obsługą `Py_LIMITED_API`, refleksją
  typów) — kompilujesz go dalej zwykłym `cc`/`gcc` jak każde rozszerzenie C.

### `numpy-config`
- `--cflags` — flaga `-I` ze ścieżką do nagłówków NumPy (`numpy/arrayobject.h` i pokrewne).
- `--pkgconfigdir` — katalog z plikiem `numpy.pc` do użycia z systemem `pkg-config` w większych
  projektach budowania (CMake, Meson).
- `--version` — wersja NumPy w tym środowisku.

## 4. Przepisy krok po kroku (przetestowane na tym serwerze, ns341156, 2026-09-28)

Wszystkie przepisy w `~/tmp/skille-proby/python-rozszerzenia-natywne/`.

### Przepis 1 — `f2py`: kompilacja podprogramu Fortranu do modułu Pythona

```fortran
! dodaj.f90
subroutine dodaj(a, b, wynik)
    real(8), intent(in) :: a, b
    real(8), intent(out) :: wynik
    wynik = a + b
end subroutine dodaj
```
```bash
f2py -c dodaj.f90 -m moj_modul
```
Wynik (potwierdzone): siedmioetapowa kompilacja przez backend `meson`/`ninja` (`[1/7]`...`[7/7]`,
komunikat `Cannot use distutils backend with Python>=3.12, using meson backend instead` — informacyjny,
nie błąd), plik `moj_modul.cpython-313-x86_64-linux-gnu.so` (47 KB).
```python
import moj_modul
print(moj_modul.dodaj(2.5, 3.5))
```
Wynik: **`6.0`** — poprawny wynik z kodu Fortranu wywołanego jak zwykła funkcja Pythona, `intent(out)`
sprawia, że `wynik` staje się **wartością zwracaną** w Pythonie, nie trzecim argumentem do przekazania.

### Przepis 2 — `f2py`: sama sygnatura, bez kompilacji (do ręcznej edycji interfejsu)

```bash
f2py dodaj.f90 -m moj_modul -h sygnatura.pyf --overwrite-signature
```
Wynik: plik `sygnatura.pyf` z czytelnym opisem interfejsu (`python module moj_modul ... subroutine
dodaj(a,b,wynik) ... real(kind=8) intent(in) :: a ...`) — edytowalny tekstowo przed właściwą kompilacją
`f2py -c sygnatura.pyf dodaj.f90 -m moj_modul`, np. żeby dodać opis parametru widoczny w `help()` w
Pythonie, czego nie da się łatwo zrobić z samego kodu źródłowego Fortranu.

### Przepis 3 — `mypyc`: kompilacja otypowanego kodu i weryfikacja poprawności

```python
# typowany.py
def dodaj(a: int, b: int) -> int:
    return a + b

def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
```
```bash
mypyc typowany.py
```
Wynik (potwierdzone, 1,65 s): pełna kompilacja przez `cc` (wywołanie widoczne w logu: flagi `-O3
-fPIC -shared`), plik `typowany.cpython-313-x86_64-linux-gnu.so` (254 KB).
```python
import typowany
print(typowany.dodaj(2, 3), typowany.fib(20))
```
Wynik: `5 6765` — identyczne z tym, co dałaby niekompilowana wersja `.py` (API i zachowanie bez zmian,
tylko implementacja teraz natywna).

### Przepis 4 — `mypyc`: zmierzone przyspieszenie na rekurencji

```python
import time, typowany
t0 = time.perf_counter(); wynik_c = typowany.fib(30); t1 = time.perf_counter()
def fib_py(n):
    if n < 2: return n
    return fib_py(n - 1) + fib_py(n - 2)
t2 = time.perf_counter(); wynik_py = fib_py(30); t3 = time.perf_counter()
print("skompilowany:", round(t1-t0, 4), "s;  czysty Python:", round(t3-t2, 4), "s")
```
Wynik (potwierdzone): skompilowany `fib(30)` → **0,0069 s**, czysty Python `fib(30)` → **0,1074 s** —
**15,7× szybciej**, ten sam algorytm (rekurencja bez memoizacji, celowo „zły” algorytmicznie przykład,
żeby uwidocznić czysty narzut interpretera). Na kodzie z pętlami/rekurencją i prostą arytmetyką (nie
wołaniami do NumPy/bibliotek C) to realistyczny rząd przyspieszenia z `mypyc` bez zmiany ani jednej
linii logiki biznesowej.

### Przepis 5 — `cffi-gen-src`: wygenerowanie kodu C z definicji FFI

```python
# moj_ffi.py
import cffi
ffibuilder = cffi.FFI()
ffibuilder.cdef("int dodaj_c(int a, int b);")
ffibuilder.set_source("_moj_ffi", "int dodaj_c(int a, int b) { return a + b; }")
```
```bash
cffi-gen-src exec-python moj_ffi.py wygenerowany.c
```
Wynik (potwierdzone): plik `wygenerowany.c`, **680 linii, 23 441 B** — pełne źródło rozszerzenia CPython
z obsługą `Py_LIMITED_API`, wygenerowane z trzylinijkowej definicji FFI. Kolejny krok (poza zakresem
samego `cffi-gen-src`) to zwykła kompilacja tego pliku: `cc -shared -fPIC $(numpy-config --cflags
2>/dev/null) -I$(python3 -c "import sysconfig; print(sysconfig.get_path('include'))") wygenerowany.c -o
_moj_ffi.so` (dokładne flagi zależą od tego, czy rozszerzenie korzysta też z NumPy).

### Przepis 6 — `cffi-gen-src`: składnia dwóch podkomend

```bash
cffi-gen-src exec-python --help
```
Wynik: `usage: cffi-gen-src exec-python [-h] [--ffi-var FFI_VAR] pyfile output` — **`output` to argument
pozycyjny, nie flaga** (pułapka: `--output-c PLIK` nie istnieje i kończy się błędem `unrecognized
arguments`, poprawnie jest `cffi-gen-src exec-python skrypt.py plik-wyjsciowy.c` jak w przepisie 5).
`--ffi-var` przydaje się, gdy skrypt źródłowy nazywa swój obiekt FFI inaczej niż domyślne `ffibuilder`
(np. `ffi = cffi.FFI()` zamiast `ffibuilder = cffi.FFI()`).

### Przepis 7 — `numpy-config`: ścieżki do kompilacji własnego rozszerzenia C

```bash
numpy-config --version
numpy-config --cflags
numpy-config --pkgconfigdir
```
Wynik (potwierdzone):
```
2.5.3
-I/danaco/programy/kod/python/srodowiska/wiedza/lib/python3.13/site-packages/numpy/_core/include
/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/lib/python3.13/site-packages/numpy/_core/lib/pkgconfig
```
Gotowa flaga `-I` do wklejenia bezpośrednio w polecenie `cc`/`gcc` przy kompilacji własnego rozszerzenia
C, które `#include <numpy/arrayobject.h>` — bez tego kompilator nie znajdzie nagłówków NumPy, bo nie
leżą w standardowej systemowej ścieżce include.

### Przepis 8 — `numpy-config`: flagi użyte naprawdę do skompilowania rozszerzenia C z C-API NumPy

```c
/* suma_numpy.c */
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <numpy/arrayobject.h>
static PyObject* suma(PyObject* self, PyObject* args) {
    PyArrayObject *arr;
    if (!PyArg_ParseTuple(args, "O!", &PyArray_Type, &arr)) return NULL;
    double total = 0, *data = (double*)PyArray_DATA(arr);
    npy_intp n = PyArray_SIZE(arr);
    for (npy_intp i = 0; i < n; i++) total += data[i];
    return PyFloat_FromDouble(total);
}
static PyMethodDef Metody[] = {{"suma", suma, METH_VARARGS, "Suma tablicy"}, {NULL, NULL, 0, NULL}};
static struct PyModuleDef modul = {PyModuleDef_HEAD_INIT, "suma_numpy", NULL, -1, Metody};
PyMODINIT_FUNC PyInit_suma_numpy(void) { import_array(); return PyModule_Create(&modul); }
```
```bash
cc -shared -fPIC $(numpy-config --cflags) -I$(python3 -c "import sysconfig; print(sysconfig.get_path('include'))") \
  suma_numpy.c -o suma_numpy.cpython-313-x86_64-linux-gnu.so
```
```python
import numpy as np, suma_numpy
tab = np.array([1.0, 2.0, 3.0, 4.5])
print(suma_numpy.suma(tab), tab.sum())
```
Wynik (potwierdzone): kompilacja **bez żadnego błędu ani ostrzeżenia**, wynik `10.5 10.5` — rozszerzenie
C korzystające bezpośrednio z `PyArray_DATA`/`PyArray_SIZE` (C-API NumPy) daje **dokładnie** ten sam
wynik co `tab.sum()`. To pełny, działający dowód, że sama flaga `-I` z `numpy-config --cflags` (bez
niej kompilator zgłosiłby `fatal error: numpy/arrayobject.h: No such file or directory`) wystarcza do
napisania własnego rozszerzenia operującego bezpośrednio na buforze pamięci tablicy NumPy, bez kopiowania
danych do/z Pythona.

### Przepis 9 — `cffi-gen-src`: wariant `read-sources` (bez wykonywania kodu Pythona)

```bash
echo 'int dodaj_c(int a, int b);' > sygnatury.cdef
echo 'int dodaj_c(int a, int b) { return a + b; }' > preludium.c
cffi-gen-src read-sources _dodaj_c sygnatury.cdef preludium.c wyjscie_rs.c
```
Wynik (potwierdzone): plik `wyjscie_rs.c` (679 linii, 23 440 B) — **ten sam rodzaj wyniku co `exec-
python` (przepis 5), ale bez uruchamiania żadnego skryptu Pythona** — `read-sources` czyta gotowe pliki
tekstowe z deklaracją C (`.cdef`) i preludium C (`.c`) zamiast wykonywać `cffi.FFI()` w Pythonie.
**Wszystkie cztery argumenty są pozycyjne** (`module_name cdef csrc output`, potwierdzona pułapka: próba
podania ich jako `--module-name`/`--cdef`/`--source` kończy się błędem `unrecognized arguments`) —
bezpieczniejszy wariant niż `exec-python`, gdy definicja FFI pochodzi z niezaufanego źródła (nie trzeba
ufać, że skrypt Pythona nie robi nic poza zdefiniowaniem FFI, bo żaden kod Pythona się tu nie wykonuje).

### Przepis 10 — `mypyc`: błąd typu wykryty przed kompilacją C

```python
# zly_typ.py
def zle(a: int, b: int) -> int:
    return a + "tekst"
```
```bash
mypyc zly_typ.py
```
Wynik (potwierdzone): `zly_typ.py:2: error: Unsupported operand types for + ("int" and "str")
[operator]` — **`mypyc` najpierw uruchamia pełną kontrolę typów `mypy`** (to ten sam silnik) i
**odmawia kompilacji**, jeśli kod nie przechodzi kontroli typów. To zaleta, nie przeszkoda: błąd łapiesz
w sekundę, zamiast czekać na niejasny błąd kompilatora C przy próbie skompilowania niepoprawnie
otypowanego kodu. Naprawa: popraw błąd typu jak przy zwykłym `mypy plik.py` (skill `narzedzia`), dopiero
potem uruchom `mypyc` ponownie.

### Przepis 11 — `cffi-gen-src`: nie znaleziono obiektu FFI o oczekiwanej nazwie

```python
# zly_ffi.py
import cffi
inna_nazwa = cffi.FFI()  # nie "ffibuilder"
inna_nazwa.cdef("int f(int x);")
inna_nazwa.set_source("_x", "int f(int x){return x;}")
```
```bash
cffi-gen-src exec-python zly_ffi.py wyjscie.c
```
Wynik (potwierdzone): `NameError: Expected to find the FFI object with the name 'ffibuilder', but it
was not found.` — narzędzie domyślnie szuka zmiennej o **dokładnie** nazwie `ffibuilder` w przestrzeni
nazw wykonanego skryptu. Naprawa — albo nazwij zmienną `ffibuilder`, albo podaj rzeczywistą nazwę jawnie:
```bash
cffi-gen-src exec-python zly_ffi.py wyjscie.c --ffi-var inna_nazwa
```
Wynik po poprawce: plik `wyjscie.c` (23 058 B) powstaje bez błędu.

### Przepis 12 — `f2py`: generowanie sygnatury nie waliduje ciała procedury — błąd ujawnia gfortran, nie f2py

```fortran
! napewnozly.f90 (dwa niezależne błędy: literówka w typie i brakujący operand)
subroutine zle(a, b, wynik)
    real(8), intent(in) :: a, b
    reall(8), intent(out) :: wynik
    wynik = a +
end subroutine zle
```
```bash
f2py -c napewnozly.f90 -m napewnozly_modul
```
Wynik (potwierdzone, pełny log bez ucinania — 88 linii): proces **przechodzi** przez etap analizy
sygnatury f2py mimo błędów w ciele procedury — `Reading fortran codes...`, `Post-processing...`, nawet
własne ostrzeżenie f2py `vars2fortran: No typespec for argument "wynik".` — i dopiero **cztery kroki
później**, na etapie `[4/7] Compiling Fortran object...`, kompilacja faktycznie się wysypuje z
**prawdziwym błędem gfortran**:
```
../napewnozly.f90:3:9:
    3 |     reall(8), intent(out) :: wynik
      |         1
Error: Malformed type-spec at (1)
../napewnozly.f90:4:15:
    4 |     wynik = a +
      |               1
Error: Syntax error in expression at (1)
```
Dopiero po tym błędzie `ninja: build stopped: subcommand failed` i cały proces `f2py` kończy się kodem
wyjścia `1` z tracebackiem Pythona (`subprocess.CalledProcessError`). **Wniosek potwierdzony pełnym
logiem:** generator sygnatury f2py (`Reading fortran codes`/`Post-processing`) nie jest tym samym co
walidacja poprawności Fortranu — realna diagnoza błędu składniowego pochodzi od **gfortran** w kroku
kompilacji, nie od samego f2py. Czytaj log `-c` **do końca**, nie tylko pierwsze linie — pierwsze,
łagodne ostrzeżenie f2py (`No typespec for argument`) nie jest jeszcze informacją o tym, że kompilacja
się nie powiedzie; prawdziwy błąd (z numerem linii i znaku) pojawia się w bloku `gfortran` bliżej końca.

## 4a. Decyzja: czy i czym przyspieszać — z pomiarem (sprawdzone 01.10.2026)

**Zasada:** najpierw profil (skill `pyinstrument`/`python-kod` — `py-spy`), potem wybór techniki
dla **jednej** gorącej funkcji, potem porównanie wyniku z wersją czystego Pythona. Kompilacja
całego programu „na wszelki wypadek” daje koszt utrzymania bez zysku.

**Pomiar 1 — pętla z rozgałęzieniami, nie do wektoryzacji** (najdłuższy ciąg Collatza poniżej
300 000; ta sama funkcja z adnotacjami typów):

| Wariant | Czas | Przyspieszenie | Koszt |
|---|---|---|---|
| CPython 3.13 | 2,09 s | 1× | — |
| `mypyc collatz.py` (ten sam plik `.py`) | 0,07 s | ~30× | kompilacja ~1,1 s, kod bez zmian |
| `cffi` + funkcja w C (`-O2`) | 0,039 s | ~54× | kompilacja 0,27 s, kod w C, ręczne typy |

Wszystkie trzy zwróciły `230631` — **zawsze porównuj wynik z wersją referencyjną**.

**Pomiar 2 — suma kwadratów `x*x` dla `range(n)`:**

| n | CPython | mypyc | numpy (`int64`) |
|---|---|---|---|
| 1 000 000 | 0,0408 s | 0,0013 s (31×) | 0,0021 s (19×) |
| 10 000 000 | 0,407 s | 0,285 s (1,4×) | 0,020 s — **wynik błędny** |

Przy n = 10 mln poprawny wynik `333333283333335000000` przekracza zakres `int64`: numpy po cichu
zwrócił `1291890006563070912` (przepełnienie bez ostrzeżenia; z `int32` jeszcze inna liczba), a
mypyc zachował poprawność, ale stracił przyspieszenie (przeszedł na arytmetykę dużych liczb Pythona).

**Wybór techniki:**

| Sytuacja | Technika | Uwagi |
|---|---|---|
| operacje na całych tablicach liczb | numpy (wektoryzacja) | sprawdź zakres typów (`int64`, `float64`), `np.errstate` nie łapie przepełnień całkowitych |
| pętle z logiką na liczbach mieszczących się w 64 bitach, kod Pythona z typami | `mypyc` | zero zmian w kodzie; zysk znika przy dużych liczbach i dynamicznym kodzie |
| gotowa biblioteka C lub kawałek algorytmu w C | `cffi` (`set_source`) | pilnuj zakresów typów C (`unsigned long`) i zwalniania pamięci |
| kod numeryczny w Fortranie (legacy) | `f2py` | uwaga na kolejność tablic (Fortran/C) i `intent(in/out)` |
| rozszerzenie C korzystające z API numpy | `numpy-config --cflags` | flagi z przepisu 7–8 |

**Lista kontrolna wyniku:** ten sam wynik co wersja czysta (także na danych brzegowych: 0,
wartości ujemne, bardzo duże), pomiar `hyperfine` lub `time.perf_counter` na danych realnej
wielkości, rozmiar i zależności artefaktu (`.so` pasuje tylko do tej wersji Pythona i
architektury — `cpython-313-x86_64-linux-gnu`).

## 5. Jakość, wydajność, limity, pułapki

- **Wydajność kompilacji:** `f2py -c` na jednym małym pliku `.f90` — kilka sekund (dominuje narzut
  uruchomienia `meson`/`ninja`, nie sama kompilacja); `mypyc` na jednym pliku — 1,65 s. Dla wielu plików
  naraz czas rośnie w przybliżeniu liniowo, nie ma tu specjalnych pułapek wydajnościowych przy małej
  skali typowej dla zadań agenta.
- **`mypyc` wymaga adnotacji typów, żeby dać realne przyspieszenie** — funkcja bez żadnych typów wciąż
  się skompiluje, ale zyskuje dużo mniej (mypyc bez typów w praktyce zbliża się do zwykłego CPythona);
  zawsze dodawaj pełne adnotacje (`def f(a: int, b: int) -> int:`, nie `def f(a, b):`) przed kompilacją,
  jeśli celem jest wydajność, nie tylko dystrybucja bez źródła.
- **Backend `meson` w `f2py`** (przepis 1) — nowość względem starszych poradników w internecie, które
  wciąż pokazują `distutils` (usunięty w Python 3.12) — jeśli napotkasz starą dokumentację `f2py`
  sugerującą flagi specyficzne dla `distutils`, mogą nie działać na tym serwerze; polecenia w tym skillu
  są sprawdzone na obecnym (meson) backendzie.
- **`cffi-gen-src exec-python` wykonuje dowolny kod Pythona ze wskazanego skryptu** (przez `import`/
  `exec`) — nie uruchamiaj na skrypcie z niezaufanego źródła bez przeglądu, dokładnie jak przy każdym
  imporcie nieznanego modułu.
- **Skompilowany moduł (`mypyc`/`f2py`) jest przywiązany do architektury i wersji Pythona** (nazwa pliku
  `*.cpython-313-x86_64-linux-gnu.so` to nie przypadek) — nie kopiuj gotowego `.so` między serwerami z
  inną wersją Pythona/architekturą, kompiluj od nowa na docelowej maszynie.
- **Sprzątanie:** `f2py -c` i `mypyc` zostawiają katalogi pośrednie (`build/`, pliki `.o`) obok wyniku —
  w katalogu roboczym zadania posprzątaj je po zakończeniu (`rm -rf build *.o`), żeby nie zaśmiecać
  wyniku oddawanego dalej dodatkowymi artefaktami kompilacji.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`f2py`/`cffi-gen-src` → `cc`/`gcc`/`cmake`:** oba generują (`cffi-gen-src`) albo od razu kompilują
  (`f2py -c`) kod natywny — przy większym projekcie z wieloma plikami źródłowymi C rozważ `cmake`
  (skill osobny) jako nadrzędny system budowania zamiast ręcznego sklejania poleceń `cc`.
  `numpy-config --cflags` wpina się jako jeden ze składników takiej konfiguracji budowania.
- **`mypyc` → `basedpyright`/`mypy`:** typowanie wymagane przez `mypyc` to dokładnie to samo typowanie,
  które sprawdza `basedpyright` (skill osobny) — uruchom kontrolę typów **przed** kompilacją `mypyc`,
  żeby złapać błędy typów wcześniej i taniej niż przez czekanie na błąd kompilacji C.
- **Weryfikacja wyniku:** po każdej kompilacji **zaimportuj skompilowany moduł i porównaj wynik z
  wersją referencyjną** (przepis 3–4: `typowany.dodaj(2,3)` musi dać to samo co czysta funkcja Pythona)
  — sama udana kompilacja (`.so` powstał, kod wyjścia `0`) nie gwarantuje poprawności logiki, tylko
  poprawność składniową/typową. Dla `f2py` dodatkowo sprawdź `intent(out)`/`intent(in)` w sygnaturze
  (`sygnatura.pyf`, przepis 2) — najczęstsza pomyłka to argument, który miał być zwracany, a trafił do
  listy argumentów wejściowych wywołania w Pythonie.

## 7. Licencja

`f2py` i `numpy-config` — część **NumPy**, licencja **BSD-3-Clause** — wolne użycie komercyjne.
`mypyc` — część projektu **mypy**, licencja **MIT**. `cffi-gen-src` — narzędzie wokół biblioteki
**CFFI**, licencja **MIT**. Kompilatory systemowe (`gfortran`, `cc`/`gcc`) — **GPL**/**GPL z wyjątkiem
runtime** (GCC Runtime Library Exception) — dotyczy samego kompilatora, nie skompilowanego przez niego
kodu wynikowego (skompilowany plik `.so` nie dziedziczy licencji GPL kompilatora, to standardowe
wyjątki licencyjne GCC dla bibliotek runtime). Wszystkie cztery narzędzia: brak modeli AI ani danych z
osobną licencją.
