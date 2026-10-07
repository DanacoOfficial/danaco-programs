---
name: clang-narzedzia
description: "Analiza statyczna i styl kodu C/C++: bear (compile_commands.json — na serwerze trzeba odfiltrować wpisy -cc1), clang-tidy 21 z plikiem .clang-tidy i run-clang-tidy, cppcheck 2.19 (projektowo, --error-exitcode), scan-build (tylko pliki faktycznie kompilowane — make clean!), clang-format z bramką --dry-run --Werror i git clang-format dla zmienionych linii, clangd --check. Sięgaj przy „przejrzyj kod C/C++ analizatorem”, „ustaw clang-tidy w projekcie”, „formatowanie C++ w CI”, „scan-build nic nie znalazł”, „compile_commands.json”."
---

# clang-narzedzia — bear, clang-tidy, cppcheck, scan-build, clang-format, clangd

## 1. Co które narzędzie łapie

| Narzędzie | Silnik | Mocna strona | Wada |
|---|---|---|---|
| `clang-tidy` | AST Clang + Clang Static Analyzer (`clang-analyzer-*`) | ścieżki wykonania, setki kontroli (bugprone, cert, modernize, performance), `--fix` | wymaga poprawnych flag kompilacji |
| `scan-build` | Clang Static Analyzer przez przechwycenie budowy | raport HTML ze ścieżką błędu krok po kroku | analizuje tylko to, co budowa faktycznie kompiluje |
| `cppcheck` | własny | nie potrzebuje kompilacji, łapie m.in. brak sprawdzenia `malloc` | inne heurystyki, czasem fałszywe alarmy |
| `clang-format` | — | jednolity styl, bramka CI | tylko formatowanie |
| `clangd --check` | jak kompilator | „czy plik parsuje się z tymi flagami” — diagnoza LSP | nie jest linterem |
| `bear` | — | `compile_commands.json` z dowolnej budowy (make, skrypty) | pułapka wrappera clang (sekcja 2) |

Wersje (01.10.2026): clang-tidy/clang-format/clangd 21.1.8, cppcheck 2.19.0, bear 3.1.6;
`run-clang-tidy`, `git-clang-format`, `clang-format-diff` w PATH. Sprawdzone na jednym pliku:
**żadne narzędzie samo nie złapało wszystkiego** — clang-tidy i scan-build: zmienna
niezainicjalizowana i wyciek; cppcheck: zmienna niezainicjalizowana i brak sprawdzenia `malloc`
(`nullPointerOutOfMemory`). Do przeglądu używaj co najmniej clang-tidy + cppcheck.

## 2. Baza poleceń kompilacji — fundament

clang-tidy, clangd i `cppcheck --project` muszą znać flagi (`-I`, `-D`, standard). Źródła:

- CMake: `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` (najlepsze, skill `cmake`).
- Meson: `build/compile_commands.json` powstaje sam.
- make, skrypty: `bear -- make` (po `make clean` — bear widzi tylko uruchomione kompilacje).

**Pułapka serwera (sprawdzone 01.10.2026):** `clang` w PATH jest nakładką, która `exec`-uje
właściwy kompilator, a bear przechwytuje wtedy także wewnętrzne wywołanie `clang -cc1`. Plik ma
2 wpisy zamiast 1, a clang-tidy kończy się `error reading 'pic': No such file or directory
[clang-diagnostic-error]`. Z `gcc`/`cc` problemu nie ma. Naprawa:

```bash
bear -- make CC=clang
jq '[.[] | select((.arguments | index("-cc1")) | not)]' compile_commands.json > cc.json && mv cc.json compile_commands.json
jq length compile_commands.json        # tyle, ile jednostek kompilacji
```

`compile_commands.json` zawiera ścieżki bezwzględne — do `.gitignore`, generuj w każdym środowisku.

## 3. clang-tidy w projekcie

### Konfiguracja `.clang-tidy` (w korzeniu repozytorium)

```yaml
Checks: '-*,bugprone-*,clang-analyzer-*,cert-*,misc-*,-misc-include-cleaner'
WarningsAsErrors: 'clang-analyzer-*'
HeaderFilterRegex: '.*'
```

```bash
clang-tidy -p . main.c                    # 0,18 s; kod 1, bo clang-analyzer-* jest błędem
run-clang-tidy -p . -j 8 -quiet           # cały projekt równolegle (0,29 s na próbie)
```

Wynik na pliku próbnym: `strcpy … insecure` (cert), `The left operand of '==' is a garbage
value [clang-analyzer-core.UndefinedBinaryOperatorResult]`, `Potential leak of memory pointed to by
'k' [clang-analyzer-unix.Malloc]`.

Jak dobierać kontrole:

- **Zacznij od `-*` i dodawaj grupy.** Bez `--checks`/`.clang-tidy` dostajesz domyślny zestaw i
  tysiące zgłoszeń z nagłówków systemowych (poprzednia próba: „Suppressed 1136 warnings … in
  non-user code”).
- Kolejność wdrażania w starym kodzie: `clang-analyzer-*` i `bugprone-*` (realne błędy) →
  `cert-*`, `concurrency-*` → `performance-*` → `modernize-*`, `readability-*` (styl, dużo zmian).
- `WarningsAsErrors` tylko dla grup, które zespół już wyczyścił — reszta zostaje ostrzeżeniem.
- Pojedynczy wyjątek w kodzie: `// NOLINT(bugprone-xyz)` z uzasadnieniem; nigdy `NOLINT` bez nazwy.
- `--fix` / `run-clang-tidy -fix` — tylko dla kontroli o jednoznacznej poprawce (`modernize-*`,
  `readability-braces-*`), w osobnym commicie, potem kompilacja i testy.
- Lista kontroli: `clang-tidy --list-checks -checks='*'`.

## 4. scan-build — raport ze ścieżką błędu

```bash
make clean                                  # KONIECZNE
scan-build -o raport make
# main.c:10:27: warning: The left operand of '==' is a garbage value [core.UndefinedBinaryOperatorResult]
# main.c:12:3: warning: Potential leak of memory pointed to by 'k' [unix.Malloc]
# scan-build: 2 bugs found.
```

**Poprzednia wersja tego skilla twierdziła, że scan-build „nie znajduje błędów”.** Przyczyna
(sprawdzona 01.10.2026): projekt był już zbudowany, `make` nic nie kompilował, więc analizator nie
miał czego analizować — „No bugs found” i usunięty pusty katalog raportu. Po `make clean` ten sam
plik daje 2 błędy. Pusty wynik scan-build zawsze weryfikuj: czy w logu są polecenia kompilacji?

Raport HTML (`raport/<data>/index.html`) pokazuje ścieżkę: „Assuming condition is false → x
declared without initial value → …”. Do przeglądu przez człowieka; dla agenta wystarczają linie
`warning:` z wyjścia. Kod wyjścia 0 nawet przy błędach — w CI dodaj `--status-bugs`.

## 5. cppcheck — drugi, niezależny silnik

```bash
cppcheck --enable=warning,performance,portability --error-exitcode=1 --inline-suppr \
  --project=compile_commands.json -q                   # kod 1 przy zgłoszeniach
cppcheck --enable=all --suppress=missingIncludeSystem src/   # bez bazy kompilacji, szerzej (styl)
```

Wynik próbny: `If memory allocation fails, then there is a possible null pointer dereference: d
[nullPointerOutOfMemory]` z notatkami „Assuming allocation function fails …” oraz `Uninitialized
variable: x [uninitvar]`. `--enable=all` dokłada `style` (np. `staticFunction`,
`constVariablePointer`) — przydatne przy porządkach, za głośne jako bramka. Wyjątki:
`// cppcheck-suppress nullPointerOutOfMemory` nad linią (z `--inline-suppr`).

## 6. Formatowanie

```bash
clang-format -style=llvm -dump-config > .clang-format     # punkt wyjścia; zmień BasedOnStyle/IndentWidth/ColumnLimit
clang-format --dry-run --Werror src/*.c                   # bramka CI: „code should be clang-formatted”, kod 1
clang-format -i src/*.c                                   # zapis
git clang-format --diff                                   # tylko linie zmienione względem HEAD
```

Sprawdzone: w pliku z niesformatowaną całością `git clang-format --diff` zaproponował zmianę
wyłącznie dopisanej linii (`int   dodatek( int a ){…}` → `int dodatek(int a) { return a + 1; }`).
W starym repozytorium to jedyny rozsądny sposób: formatowanie całości robi się raz, osobnym commitem,
dopisanym do `.git-blame-ignore-revs`.

Wybór stylu: zastany styl projektu wygrywa; dla nowego — `LLVM` lub `Google` z `ColumnLimit: 100`.
Nie zmieniaj stylu w trakcie innej pracy.

## 7. clangd --check

```bash
clangd --check=src/plik.c         # „All checks completed, 0 errors” albo lista błędów z kodami
```

Służy do sprawdzenia, czy edytor/LSP widzi plik poprawnie (flagi z `compile_commands.json`,
nagłówki). „0 errors” nie oznacza braku błędów logicznych — to robota sekcji 3–5. Integracja z
edytorem i agentem: skill `serwery-jezyka-lsp`.

## 8. Przepis: przegląd kodu C/C++ przed oddaniem

1. `make clean && bear -- make` (+ filtr `-cc1` przy clang) albo CMake z eksportem.
2. Kompilacja bez błędów — błąd kompilacji blokuje analizę we wszystkich narzędziach.
3. `clang-format --dry-run --Werror` na zmienionych plikach (lub `git clang-format --diff` pusty).
4. `run-clang-tidy -p . -j 8` z `.clang-tidy` projektu.
5. `cppcheck --project=compile_commands.json --enable=warning,performance,portability --error-exitcode=1`.
6. Opcjonalnie `scan-build --status-bugs make` po `make clean` (raport HTML dla recenzenta).
7. Dynamicznie: testy pod ASan/UBSan (skill `clang`).
8. Raport: zgłoszenia pogrupowane wg narzędzia i kontroli, każde z decyzją (poprawione / wyjątek z
   uzasadnieniem / fałszywy alarm).

## 9. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `error reading 'pic'` w clang-tidy | wpis `clang -cc1` w bazie z bear | filtr jq z sekcji 2 |
| `scan-build: No bugs found`, katalog raportu usunięty | nic nie zostało skompilowane | `make clean` przed scan-build |
| tysiące ostrzeżeń z `/usr/include` | brak `Checks` / `HeaderFilterRegex` łapie wszystko | `-*,…` i filtr nagłówków projektu |
| `fatal error: 'x.h' file not found` w clang-tidy | brak bazy kompilacji / zły `-p` | `-p katalog_z_compile_commands` |
| bramka formatowania zawsze przechodzi | `clang-format` bez `--dry-run --Werror` zwraca 0 | dodaj obie flagi |
| `$?` = 141 przy `clang-format … | head` | SIGPIPE w potoku | bez potoku albo `${PIPESTATUS[0]}` |
| `bear` daje pusty plik | budowa nic nie kompilowała | `make clean` |
| cppcheck kod 0 mimo zgłoszeń | brak `--error-exitcode` | `--error-exitcode=1` |

## 10. Łączenie z innymi programami

- `clang` — sanitizery, fuzzing, pokrycie (dynamiczna strona tej samej kontroli).
- `cmake` — `CMAKE_EXPORT_COMPILE_COMMANDS`, `CMAKE_CXX_CLANG_TIDY` (clang-tidy przy każdej kompilacji).
- `narzedzia-c-cpp` — ccache, mold, doxygen.
- `jakosc-i-bezpieczenstwo-repozytorium` — include-what-you-use (porządki w `#include`).
- `lefthook` — `git clang-format --diff` jako hak pre-commit.
- `semgrep`, `ast-grep` — własne reguły wzorców dla C/C++.

Licencje: narzędzia LLVM — Apache-2.0 z wyjątkami LLVM; cppcheck — GPL-3.0; bear — GPL-3.0.
