---
name: llvm-cov
description: "llvm-cov 21.1.8 z llvm-profdata tworzy raporty pokrycia source-based dla programów C i C++ budowanych clangiem z -fprofile-instr-generate -fcoverage-mapping: podsumowanie (report), kod z licznikami wykonań i gałęziami (show, HTML), eksport lcov i JSON oraz tryb gcov dla clang --coverage. Używaj zawsze, gdy trzeba zmierzyć, które wiersze, funkcje i gałęzie kodu C lub C++ wykonują testy, ustawić próg pokrycia w CI albo przygotować raport HTML lub lcov. Rust mierzy cargo-llvm-cov, a dane GCC czyta gcov lub gcovr."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1035
  program: llvm-cov
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "21.1.8"
---

# llvm-cov

Pokrycie source-based pokazuje, które wiersze, funkcje i gałęzie kodu wykonały testy, na podstawie
instrumentacji dodanej przez kompilator. Praca ma trzy etapy: budowa z instrumentacją (`clang`), uruchomienie
programu lub testów (powstają pliki `.profraw`) i raport (`llvm-profdata` scala dane, `llvm-cov` je czyta).
Dokładność zależy od tego, że raport i budowa pochodzą z tej samej wersji LLVM: tu to clang 21.1.8.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `llvm-cov`, `llvm-profdata` (alias z pakietu clang), `clang` do budowy |
| wersja | LLVM 21.1.8 |
| kompilator | tylko `clang` z `/danaco-nexus/danaco-programs/bin`; kod Rust ma `cargo-llvm-cov` |
| pliki danych | `default.profraw` w bieżącym katalogu, jeśli nie ustawisz `LLVM_PROFILE_FILE` |
| gcov | `llvm-cov gcov` czyta tylko dane z `clang --coverage`; dane `gcc --coverage` (GCC 15) czyta `gcov` |

## Kolejność pracy

```bash
clang -fprofile-instr-generate -fcoverage-mapping -O0 -o program program.c
LLVM_PROFILE_FILE="pokrycie-%p.profraw" ./program dane1
LLVM_PROFILE_FILE="pokrycie-%p.profraw" ./program dane2
llvm-profdata merge -sparse -o program.profdata pokrycie-*.profraw
llvm-cov report ./program -instr-profile=program.profdata
llvm-cov show ./program -instr-profile=program.profdata -show-branches=count program.c
```

- `%p` w nazwie to numer procesu, więc każde uruchomienie zapisuje osobny plik. Bez niego następny przebieg nadpisuje `default.profraw`.
- `-O0` daje czytelne wiersze; przy optymalizacji liczniki są poprawne, ale mniej intuicyjne.
- Gdy testy to wiele programów, podaj kolejne binarki jako `-object` i jeden wspólny plik `.profdata`.

`scripts/zbuduj-z-pokryciem.sh` i `scripts/raport-pokrycia.sh` wykonują te kroki, a drugi dodaje próg dla CI.

## Przepisy

### Wersja

```bash przepis
llvm-cov --version | head -1
llvm-profdata --version | head -1
# oczekiwane: LLVM version 21.1.8
```

### Raport z dwóch uruchomień

```bash przepis
cp "$SKILL_DIR/assets/kalk.c" kalk.c
clang -fprofile-instr-generate -fcoverage-mapping -O0 -o kalk kalk.c
export LLVM_PROFILE_FILE="cov-%p.profraw"
./kalk 10 2 > /dev/null
./kalk 7 0 > /dev/null
llvm-profdata merge -sparse -o kalk.profdata cov-*.profraw
llvm-cov report ./kalk -instr-profile=kalk.profdata | grep -o 'TOTAL .*82.35%' | head -1 | grep -o '82.35%' | head -1
# oczekiwane: 82.35%
```

### Wiersze niewykonane przez testy

```bash przepis
cp "$SKILL_DIR/assets/kalk.c" kalk.c
clang -fprofile-instr-generate -fcoverage-mapping -O0 -o kalk kalk.c
LLVM_PROFILE_FILE=k.profraw ./kalk 10 2 > /dev/null
llvm-profdata merge -sparse -o k.profdata k.profraw
llvm-cov show ./kalk -instr-profile=k.profdata kalk.c | grep -E '^ +[0-9]+\| +0\|' | head -3
# oczekiwane: if (x < 0) return -1;
```

### Eksport lcov i JSON

```bash przepis
cp "$SKILL_DIR/assets/kalk.c" kalk.c
clang -fprofile-instr-generate -fcoverage-mapping -O0 -o kalk kalk.c
LLVM_PROFILE_FILE=k.profraw ./kalk 10 2 > /dev/null
llvm-profdata merge -sparse -o k.profdata k.profraw
llvm-cov export ./kalk -instr-profile=k.profdata -format=lcov | grep -c '^SF:'
llvm-cov export -summary-only ./kalk -instr-profile=k.profdata | jq '.data[0].totals.functions.percent'
# oczekiwane: 1
# oczekiwane: 100
```

### Próg pokrycia dla CI

```bash przepis
cp "$SKILL_DIR/assets/kalk.c" kalk.c
bash "$SKILL_DIR/scripts/zbuduj-z-pokryciem.sh" kalk.c kalk
LLVM_PROFILE_FILE="cov-%p.profraw" ./kalk 10 2 > /dev/null
bash "$SKILL_DIR/scripts/raport-pokrycia.sh" ./kalk --min-linie 95 || echo "kod=$?"
# oczekiwane: poniżej progu
# oczekiwane: kod=1
```

### Tryb gcov dla clang --coverage

```bash przepis
cp "$SKILL_DIR/assets/kalk.c" kalk.c
clang --coverage -O0 -o kalkc kalk.c
./kalkc 3 1 > /dev/null
llvm-cov gcov kalkc-kalk.gcda | grep -o 'Lines executed:[0-9.]*% of [0-9]*'
# oczekiwane: Lines executed:80.00% of 15
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `error: no profile data available` albo pusty raport | program nie zakończył się normalnie lub brak plików `.profraw` | `exit()` zamiast `_exit`, sprawdź `LLVM_PROFILE_FILE` |
| pokrycie niższe niż oczekiwane | `default.profraw` nadpisany drugim uruchomieniem | `%p` w `LLVM_PROFILE_FILE` i `merge` |
| `Invalid .gcno File!` | dane z `gcc --coverage` | `gcov`, `gcovr` albo zbuduj `clang --coverage` |
| `malformed instrumentation profile data` | wersje LLVM budowy i raportu różne | raport tą samą wersją, co budowa |
| raport pokazuje obce pliki | nagłówki systemowe i biblioteki | `-ignore-filename-regex='/usr/|/danaco-nexus/danaco-programs/'` |
| ścieżki nie pasują po przeniesieniu | mapowanie ma bezwzględne ścieżki | `-path-equivalence=STARA,NOWA` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/reports-and-options.md` | opcje `report`, `show`, `export`; gałęzie, regiony, filtry, HTML, lcov i JSON |
| `references/ci-and-trials.md` | próg w CI, wiele testów, testy w kontenerze, pokrycie fuzzingu i sanitizery |
| `scripts/zbuduj-z-pokryciem.sh` | budowa clangiem z instrumentacją i kontrolą, że mapowanie powstało |
| `scripts/raport-pokrycia.sh` | scalenie plików `.profraw`, raport, próg dla CI, HTML i lcov |
| `assets/kalk.c` | program pokazowy z funkcjami o różnym pokryciu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llvm-cov` · danaco-id-1035 · plik `SKILL.md`
