---
name: numpy-config
description: "numpy-config (NumPy 2.5.3, środowisko python-wiedza) wypisuje flagę kompilatora z ścieżką do nagłówków C NumPy (--cflags) oraz katalog pkg-config z plikiem numpy.pc (--pkgconfigdir), potrzebne do budowy własnych rozszerzeń C, Cython i projektów meson korzystających z tablic NumPy. Sięgaj po ten skill przy zleceniach: skompiluj rozszerzenie C używające numpy/arrayobject.h, ustaw PKG_CONFIG_PATH dla numpy w meson, napraw błąd fatal error numpy/arrayobject.h not found, sprawdź wersję NumPy używaną do budowy. Rozszerzenie zbudowane z tymi ścieżkami ładuj interpreterem python-wiedza, bo python3 środowiska narzedzia nie ma NumPy. Kompilacja otypowanego Pythona to mypyc, a wiązanie z biblioteką C to cffi-gen-src."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0804
  program: numpy-config
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.5.3"
---

# numpy-config — flagi kompilacji dla rozszerzeń korzystających z NumPy

`numpy-config` podaje dwie rzeczy potrzebne, gdy własny kod w C lub Cython włącza `numpy/arrayobject.h`: flagę `-I` do nagłówków
NumPy oraz katalog z plikiem `numpy.pc` dla `pkg-config` i meson. Nagłówki NumPy nie leżą w systemowej ścieżce include, więc
bez tych ścieżek kompilator kończy się błędem `numpy/arrayobject.h: No such file or directory`. Polecenie jest drobne, ale
rozstrzyga o powodzeniu budowy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `numpy-config` → `/danaco-nexus/danaco-programs/bin/numpy-config`, NumPy 2.5.3 ze środowiska `wiedza` (Python 3.13) |
| opcje | `--version`, `--cflags`, `--pkgconfigdir`, `-h` |
| `--cflags` | `-I…/wiedza/lib/python3.13/site-packages/numpy/_core/include` |
| `--pkgconfigdir` | `…/numpy/_core/lib/pkgconfig` (plik `numpy.pc`) |
| interpreter | `python-wiedza` ładuje NumPy; `python3` w PATH (środowisko `narzedzia`) NumPy nie ma |
| nagłówki Pythona | `python-wiedza -c "import sysconfig; print(sysconfig.get_path('include'))"` |

## Zasady pracy

1. **Buduj i ładuj tym samym interpreterem.** Ścieżki wskazują NumPy środowiska `wiedza`; rozszerzenie zbudowane z nimi
   importuj przez `python-wiedza`, a nagłówki Pythona i końcówkę pliku (`EXT_SUFFIX`) pobieraj od tego samego interpretera.
2. **Zawsze dodawaj `-I` z wyniku `numpy-config --cflags`** oraz nagłówki Pythona; sam `Python.h` nie wystarcza.
3. **Wywołaj `import_array()`** w funkcji inicjującej modułu przed użyciem C-API NumPy; bez tego pierwsze wywołanie funkcji
   NumPy kończy się awarią.
4. **Meson szuka NumPy przez pkg-config.** Ustaw `PKG_CONFIG_PATH=$(numpy-config --pkgconfigdir)` przed `meson setup`,
   inaczej zgłosi brak zależności.
5. **Sprawdź typ i ciągłość tablicy** w kodzie C (`PyArray_TYPE`, `PyArray_IS_C_CONTIGUOUS`) przed rzutowaniem
   `PyArray_DATA`; przykład w `assets/` zakłada tablicę `float64`.
6. **Wersja ABI.** Rozszerzenie zbudowane z nagłówkami NumPy 2.x działa z NumPy 2.x; przy zmianie wersji NumPy skompiluj ponownie.

## Procedura

1. `numpy-config --version` i `--cflags` — potwierdź wersję i ścieżkę.
2. Napisz rozszerzenie z `#include <numpy/arrayobject.h>` i `import_array()` (wzór: `assets/suma_numpy.c`).
3. Skompiluj: `gcc -shared -fPIC -O2 FLAGI -I<nagłówki Pythona> plik.c -o moduł<EXT_SUFFIX>`, gdzie `FLAGI` to wynik `numpy-config --cflags`.
4. Sprawdź w `python-wiedza`: porównaj wynik z odpowiednikiem NumPy na tych samych danych.

## Przepisy

### Przepis 1: wersja i opcje

```bash przepis
numpy-config --version
numpy-config --help > pomoc.txt 2>&1
for o in --cflags --pkgconfigdir --version; do grep -q -e "$o" pomoc.txt && echo "opcja $o"; done
# oczekiwane: 2.5.3
# oczekiwane: opcja --cflags
# oczekiwane: opcja --pkgconfigdir
```

### Przepis 2: flaga nagłówków wskazuje istniejący katalog

```bash przepis
flaga=$(numpy-config --cflags)
katalog=${flaga#-I}
test -f "$katalog/numpy/arrayobject.h" && echo "nagłówek jest"
echo "$katalog" | grep -o 'numpy/_core/include'
# oczekiwane: nagłówek jest
# oczekiwane: numpy/_core/include
```

### Przepis 3: kompilacja rozszerzenia z C-API NumPy

```bash przepis
nagl=$(python-wiedza -c "import sysconfig; print(sysconfig.get_path('include'))")
koncowka=$(python-wiedza -c "import sysconfig; print(sysconfig.get_config_var('EXT_SUFFIX'))")
flagi=$(numpy-config --cflags)
gcc -shared -fPIC -O2 $flagi -I"$nagl" "$SKILL_DIR/assets/suma_numpy.c" -o "suma_numpy$koncowka"
python-wiedza -c "
import numpy as np, suma_numpy
t = np.array([1.0, 2.0, 3.0, 4.5])
print(suma_numpy.suma(t), t.sum())
"
# oczekiwane: 10.5 10.5
```

### Przepis 4: bez flagi kompilator nie znajduje nagłówków

```bash przepis
nagl=$(python-wiedza -c "import sysconfig; print(sysconfig.get_path('include'))")
LC_ALL=C gcc -shared -fPIC -I"$nagl" "$SKILL_DIR/assets/suma_numpy.c" -o zly.so > blad.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'numpy/arrayobject.h: No such file or directory' blad.txt
# oczekiwane: kod=1
# oczekiwane: numpy/arrayobject.h: No such file or directory
```

### Przepis 5: pkg-config dla meson

```bash przepis
export PKG_CONFIG_PATH="$(numpy-config --pkgconfigdir)"
pkg-config --modversion numpy
pkg-config --cflags numpy | grep -c 'numpy/_core'
# oczekiwane: 2.5.3
# oczekiwane: 1
```

### Przepis 6: python3 z PATH nie ma NumPy

```bash przepis
python3 -I -c "import numpy" > blad.txt 2>&1 || echo "kod=$?"
grep -m1 -o "No module named 'numpy'" blad.txt
python-wiedza -c "import numpy; print('python-wiedza ma numpy', numpy.__version__)"
# oczekiwane: kod=1
# oczekiwane: No module named 'numpy'
# oczekiwane: python-wiedza ma numpy 2.5.3
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `numpy/arrayobject.h: No such file or directory` | brak `-I` z wyniku `numpy-config --cflags` | dodaj wynik polecenia do `gcc` |
| `ModuleNotFoundError: numpy` przy imporcie | ładowanie interpreterem `python3` (bez NumPy) | `python-wiedza` |
| awaria przy pierwszym użyciu tablicy | brak `import_array()` w funkcji inicjującej | dodaj wywołanie w `PyInit_…` |
| meson zgłasza brak zależności numpy | `numpy.pc` poza `PKG_CONFIG_PATH` | `PKG_CONFIG_PATH=$(numpy-config --pkgconfigdir)` |
| błędny wynik dla tablicy innego typu | kod zakłada `float64` | sprawdź `PyArray_TYPE` i konwertuj |
| import rozszerzenia kończy się błędem po zmianie NumPy | inna wersja nagłówków | skompiluj ponownie |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [assets/suma_numpy.c](assets/suma_numpy.c) | gdy potrzebujesz wzoru rozszerzenia C używającego tablic NumPy |
| [references/f2py-fortran.md](references/f2py-fortran.md) | gdy trzeba wywołać podprogram Fortranu z Pythona poleceniem f2py (przepisy, zasady, diagnoza błędów) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `numpy-config` · danaco-id-0804 · plik `SKILL.md`
