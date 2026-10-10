---
name: cffi-gen-src
description: "cffi-gen-src (cffi 2.1.1, środowisko narzedzia) generuje plik źródłowy C modułu rozszerzenia CFFI bez jego kompilacji: ze skryptu Pythona z obiektem ffibuilder (exec-python) albo z gotowych plików cdef i prologu C (read-sources), co nadaje się do budowy przez meson lub setuptools. Sięgaj po ten skill przy zleceniach: wygeneruj kod C wiązania CFFI, wywołaj funkcję biblioteki C z Pythona, zbuduj rozszerzenie CFFI poza setuptools, wygeneruj źródło raz i zapisz je w repozytorium, napraw błąd Expected to find the FFI object. Tryb exec-python uruchamia kod skryptu, więc nie stosuj go do niezaufanych plików, a samo wywołanie biblioteki bez kompilacji daje ctypes. Fortran owija f2py, a przyspieszenie kodu Pythona daje mypyc lub nuitka."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0662
  program: cffi-gen-src
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.1.1"
---

# cffi-gen-src — źródło C wiązania CFFI

CFFI łączy Pythona z kodem w C. `cffi-gen-src` robi z tego jeden, wyodrębniony krok: z opisu interfejsu (deklaracje `cdef` i
prolog w C) generuje pełny plik `.c` modułu rozszerzenia, bez kompilacji. Plik możesz zapisać w repozytorium i skompilować
później dowolnym systemem budowy (meson, setuptools, goły `gcc`), bez zależności od `cffi` w środowisku budującym.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cffi-gen-src` → `/danaco-nexus/danaco-programs/bin/cffi-gen-src`, cffi 2.1.1, środowisko `narzedzia` (Python 3.13) |
| podkomendy | `exec-python SKRYPT WYJSCIE.c [--ffi-var NAZWA]` i `read-sources MODUŁ CDEF PROLOG WYJSCIE.c` |
| `python3` w PATH | z tego samego środowiska — ma `cffi` i `sysconfig` do znalezienia nagłówków |
| kompilator | `gcc`; nagłówki Pythona z `sysconfig.get_path("include")`, końcówka pliku z `EXT_SUFFIX` (`.cpython-313-x86_64-linux-gnu.so`) |
| wynik | plik C około 23 KB (680 wierszy) już dla jednej funkcji |

## Zasady pracy

1. **`exec-python` uruchamia Twój skrypt.** Wymaga w nim obiektu o nazwie `ffibuilder` z wywołanym `set_source()`; inna
   nazwa daje `NameError: Expected to find the FFI object with the name 'ffibuilder'` i naprawia ją `--ffi-var nazwa`
   (przepis 6). Nie uruchamiaj go na niezaufanych skryptach.
2. **`read-sources` nie wykonuje kodu Pythona.** Czyta dwa pliki tekstowe (deklaracje `cdef` i prolog C), więc jest
   bezpieczniejszy dla cudzych definicji. Wszystkie cztery argumenty są pozycyjne.
3. **Argument wyjściowy jest pozycyjny.** Nie ma flagi `--output`; plik wynikowy podajesz jako ostatni argument.
4. **Narzędzie tylko generuje.** Moduł `.so` powstaje po kompilacji `gcc -shared -fPIC -I<nagłówki Pythona>`. Skrypt
   `generuj-i-zbuduj.sh` robi wszystkie kroki i sprawdza import.
5. **Biblioteki zewnętrzne dołączasz przy linkowaniu** (`-lm` dla funkcji z `math.h`); w opisie `set_source` prolog ma
   zawierać odpowiedni `#include`.
6. **Moduł pasuje do wersji Pythona i architektury** (końcówka nazwy pliku); kompiluj ponownie na maszynie docelowej.
7. **Do samego wywołania istniejącej biblioteki `.so` bez kompilacji** wystarczy `ctypes`; CFFI w trybie API ma sens, gdy
   potrzebujesz kontroli typów kompilatora, makr lub struktur z nagłówków.

## Procedura

1. Opisz interfejs: `ffibuilder.cdef("int dodaj_c(int a, int b);")` i `ffibuilder.set_source("_dodaj", "…kod C…")`.
2. Wygeneruj źródło: `cffi-gen-src exec-python budowa.py _dodaj.c`.
3. Skompiluj i sprawdź import: `bash $SKILL_DIR/scripts/generuj-i-zbuduj.sh budowa.py wyjscie [biblioteki]`.
4. Wywołaj funkcję: `from _dodaj import lib; lib.dodaj_c(2, 40)`.
5. Wygenerowane źródło zapisz w repozytorium, jeśli budowa ma nie zależeć od `cffi`.

## Przepisy

Skrypty próbne w `assets/`: `dodawanie.py` (własna funkcja w C), `pierwiastek.py` (funkcja z `math.h`), `inna_nazwa.py`
(obiekt `ffi` zamiast `ffibuilder`).

### Przepis 1: podkomendy

```bash przepis
cffi-gen-src --help > pomoc.txt 2>&1
cffi-gen-src exec-python --help > pomoc-exec.txt 2>&1
grep -c -e 'exec-python' -e 'read-sources' pomoc.txt | awk '{print ($1 >= 2) ? "podkomendy-sa" : "brak"}'
grep -m1 -o 'exec-python \[-h\] \[--ffi-var FFI_VAR\] pyfile output' pomoc-exec.txt
# oczekiwane: podkomendy-sa
# oczekiwane: exec-python [-h] [--ffi-var FFI_VAR] pyfile output
```

### Przepis 2: generowanie źródła ze skryptu

```bash przepis
cffi-gen-src exec-python "$SKILL_DIR/assets/dodawanie.py" _dodaj.c > /dev/null 2>&1
test -s _dodaj.c && echo "źródło powstało"
grep -c 'dodaj_c' _dodaj.c | awk '{print ($1 > 0) ? "funkcja-w-zrodle" : "brak"}'
grep -m1 -o 'PyInit__dodaj' _dodaj.c
# oczekiwane: źródło powstało
# oczekiwane: funkcja-w-zrodle
# oczekiwane: PyInit__dodaj
```

### Przepis 3: kompilacja i wywołanie z Pythona

```bash przepis
bash "$SKILL_DIR/scripts/generuj-i-zbuduj.sh" "$SKILL_DIR/assets/dodawanie.py" wyjscie > budowa.txt
cat budowa.txt | head -n 1
cd wyjscie
python3 -I -c "import sys; sys.path.insert(0, '.'); from _dodaj import lib; print('2+40 =', lib.dodaj_c(2, 40))"
# oczekiwane: zaimportowano _dodaj
# oczekiwane: 2+40 = 42
```

### Przepis 4: tryb read-sources bez wykonywania kodu Pythona

```bash przepis
echo 'int dodaj_c(int a, int b);' > sygnatury.cdef
echo 'int dodaj_c(int a, int b) { return a + b; }' > prolog.c
cffi-gen-src read-sources _dodaj2 sygnatury.cdef prolog.c wyjscie2.c > /dev/null 2>&1
test -s wyjscie2.c && echo "źródło powstało"
grep -m1 -o 'PyInit__dodaj2' wyjscie2.c
# oczekiwane: źródło powstało
# oczekiwane: PyInit__dodaj2
```

### Przepis 5: funkcja z biblioteki systemowej (math.h)

```bash przepis
bash "$SKILL_DIR/scripts/generuj-i-zbuduj.sh" "$SKILL_DIR/assets/pierwiastek.py" wyjscie m > budowa.txt
cd wyjscie
python3 -I -c "import sys; sys.path.insert(0, '.'); from _matma import lib; print('sqrt(144) =', lib.sqrt(144.0))"
# oczekiwane: sqrt(144) = 12.0
```

### Przepis 6: zła nazwa obiektu FFI i poprawka

```bash przepis
cffi-gen-src exec-python "$SKILL_DIR/assets/inna_nazwa.py" zly.c > blad.txt 2>&1 || echo "kod=$?"
grep -m1 -o "Expected to find the FFI object with the name 'ffibuilder'" blad.txt
cffi-gen-src exec-python --ffi-var ffi "$SKILL_DIR/assets/inna_nazwa.py" dobry.c > /dev/null 2>&1
test -s dobry.c && echo "poprawka działa"
# oczekiwane: kod=1
# oczekiwane: Expected to find the FFI object with the name 'ffibuilder'
# oczekiwane: poprawka działa
```

### Przepis 7: błędne użycie skryptu paczki

```bash przepis
bash "$SKILL_DIR/scripts/generuj-i-zbuduj.sh" nie-ma.py wyjscie > /dev/null 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: użycie: generuj-i-zbuduj.sh SKRYPT.py KATALOG_WYJSCIOWY
```

### Przepis 8: budowa w projekcie meson lub setuptools

```bash przepis-bez-uruchomienia
# powód: wymaga projektu z plikiem meson.build lub pyproject.toml i narzędzi budowy poza zakresem próby
cffi-gen-src exec-python budowa_ffi.py src/_zegar.c
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NameError: Expected to find the FFI object …` | obiekt nie nazywa się `ffibuilder` | zmień nazwę albo `--ffi-var nazwa` |
| `unrecognized arguments` | podano nieistniejące flagi (`--output`, `--module-name`) | argumenty pozycyjne: skrypt, plik wyjściowy |
| plik `.c` jest, ale nie ma modułu | narzędzie tylko generuje | skompiluj `gcc -shared -fPIC -I… plik.c -o moduł$EXT` |
| `undefined symbol: sqrt` przy imporcie | brak linkowania biblioteki | dodaj `-lm` (parametr skryptu) |
| `ModuleNotFoundError: cffi` | inny interpreter niż środowisko `narzedzia` | użyj `python3` z PATH tego serwera |
| moduł nie ładuje się na innej maszynie | inna wersja Pythona lub architektura | skompiluj na maszynie docelowej |
| skrypt wykonał niechciany kod | `exec-python` uruchamia skrypt | `read-sources` dla niezaufanych definicji |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/cffi-tryby-i-budowa.md](references/cffi-tryby-i-budowa.md) | gdy wybierasz tryb CFFI (API lub ABI), składasz budowę w meson lub setuptools albo porównujesz z ctypes |
| [scripts/generuj-i-zbuduj.sh](scripts/generuj-i-zbuduj.sh) | gdy chcesz jednym poleceniem wygenerować źródło, skompilować moduł i sprawdzić import |
| [assets/dodawanie.py](assets/dodawanie.py) | gdy potrzebujesz wzoru z własną funkcją w C |
| [assets/pierwiastek.py](assets/pierwiastek.py) | gdy potrzebujesz wzoru z funkcją z biblioteki systemowej |
| [assets/inna_nazwa.py](assets/inna_nazwa.py) | gdy ćwiczysz opcję `--ffi-var` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cffi-gen-src` · danaco-id-0662 · plik `SKILL.md`
