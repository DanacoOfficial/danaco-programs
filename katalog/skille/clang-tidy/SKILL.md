---
name: clang-tidy
description: "Analizuje statycznie kod C i C++ (clang-tidy 21.1.8, 584 kontrole): clang-analyzer (ścieżki wykonania: zmienne niezainicjalizowane, wycieki, dereferencje null), bugprone, cert, concurrency, performance, modernize, readability; konfiguracja .clang-tidy, WarningsAsErrors jako kontrola, --fix dla poprawek mechanicznych, run-clang-tidy równolegle na całym projekcie, NOLINT dla wyjątków. Używaj zawsze przy przeglądzie kodu C/C++ przed scaleniem, przy szukaniu błędów bez uruchamiania, przy unowocześnianiu kodu C++ (nullptr, auto, override) i przy ustawianiu analizatora w CI."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0667
  program: clang-tidy
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.1.8"
---

# clang-tidy — analiza statyczna C i C++

clang-tidy parsuje plik jak kompilator (stąd potrzeba flag z `compile_commands.json`) i uruchamia na drzewie
składni wybrane kontrole, w tym Clang Static Analyzer (`clang-analyzer-*`), który śledzi ścieżki wykonania.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `clang-tidy` → `/danaco-nexus/danaco-programs/bin/clang-tidy`; `Ubuntu LLVM version 21.1.8` |
| aliasy | `clang-tidy-21`, `run-clang-tidy` (`-21`, `.py`), `clang-tidy-diff-21.py` |
| kontrole | `clang-tidy --list-checks -checks='*'` → 584 |
| kody wyjścia | 0 przy samych ostrzeżeniach; **1, gdy zgłoszenie z `WarningsAsErrors`** albo błąd kompilacji pliku |

## Kiedy clang-tidy, a kiedy inny program

| Zadanie | Program |
|---|---|
| kontrole z flagami projektu, poprawki `--fix` | **clang-tidy** |
| analiza bez bazy kompilacji, inne heurystyki (malloc bez sprawdzenia) | `cppcheck` |
| raport HTML ścieżki błędu dla człowieka | `scan-build` |
| błędy w czasie działania | `clang -fsanitize=address,undefined`, `valgrind` |
| formatowanie | `clang-format` |
| porządek w `#include` | `include-what-you-use` |

Żadne narzędzie samo nie łapie wszystkiego: na projekcie próbnym cppcheck znalazł brak sprawdzenia
`malloc`, którego clang-tidy nie zgłosił. Do przeglądu używaj co najmniej clang-tidy i cppcheck.

## Flagi kompilacji

- `clang-tidy -p KATALOG plik.c` — flagi z `KATALOG/compile_commands.json` (CMake z eksportem, `bear`).
- `clang-tidy plik.c -- -Iinclude -DX=1 -std=c11` — flagi podane wprost po `--`, bez bazy.
- Bez `-p` i bez `--` clang-tidy szuka bazy w górę drzewa; nie znajdując jej, zgaduje i zgłasza fałszywe
  `file not found`.

## Przepisy

Skrypt `scripts/projekt-probny.sh` zakłada projekt C z trzema celowymi błędami (zmienna niezainicjalizowana
w `main.c:8`, wyciek `k` w `main.c:17`, `strcpy`).

### Konfiguracja projektu i kontrola

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
bear -- make CC=clang > /dev/null
printf "Checks: '-*,bugprone-*,clang-analyzer-*,cert-*'\nWarningsAsErrors: 'clang-analyzer-*'\n" > .clang-tidy
clang-tidy -p . main.c > wynik.txt 2>&1 || echo "kod=$?"
grep -oE '\[clang-analyzer-[a-zA-Z.]+' wynik.txt | sort -u
grep -o 'Suppressed [0-9]* warnings' wynik.txt
# oczekiwane: kod=1
# oczekiwane: [clang-analyzer-core.UndefinedBinaryOperatorResult
# oczekiwane: [clang-analyzer-unix.Malloc
# oczekiwane: Suppressed 2650 warnings
```

Tysiące ukrytych ostrzeżeń pochodzi z nagłówków systemowych — dlatego zawsze zaczynaj `Checks` od `-*`
i ustaw `HeaderFilterRegex` na nagłówki projektu. Wzorzec pliku: `assets/clang-tidy.yaml`.

### Cały projekt równolegle

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
bear -- make CC=clang > /dev/null
run-clang-tidy -p . -quiet -j 2 -checks='-*,clang-analyzer-*' > rct.txt 2>&1
grep -c 'warning:' rct.txt
grep -o 'main.c:17:2: warning: Potential leak of memory pointed to by .k.' rct.txt
# oczekiwane: 3
# oczekiwane: main.c:17:2: warning: Potential leak of memory pointed to by 'k'
```

`run-clang-tidy` bierze wszystkie pliki z bazy; `-j` ogranicz na współdzielonym serwerze do 4. W CI analizuj
tylko zmienione pliki: `git diff -U0 origin/main | clang-tidy-diff-21.py -p1 -path .`.

### Poprawki mechaniczne (--fix)

```bash przepis
printf '#include <stddef.h>\nint f(int *p) {\n  if (p == NULL)\n    return 0;\n  return *p;\n}\n' > m.cpp
clang-tidy --checks='-*,modernize-use-nullptr' m.cpp -- 2>&1 | grep -o 'use nullptr \[modernize-use-nullptr\]'
clang-tidy --checks='-*,modernize-use-nullptr' --fix m.cpp -- > /dev/null 2>&1
grep -o 'p == nullptr' m.cpp
# oczekiwane: use nullptr [modernize-use-nullptr]
# oczekiwane: p == nullptr
```

`--fix` zapisuje pliki bez kopii: stosuj go na czystym drzewie git, tylko dla kontroli o jednoznacznej
poprawce (`modernize-*`, `readability-braces-around-statements`), w osobnym commicie, potem kompilacja i testy.

### Wyjątek w kodzie (NOLINT)

```bash przepis
printf 'int g(int *p) {\n  int x = *p;\n  x = 5; // NOLINT(clang-analyzer-deadcode.DeadStores)\n  return 0;\n}\n' > n.c
clang-tidy --checks='-*,clang-analyzer-deadcode.*' n.c -- 2>&1 | grep -oE 'deadcode.DeadStores\]|Suppressed 1 warnings \(1 NOLINT\)'
# oczekiwane: deadcode.DeadStores]
# oczekiwane: Suppressed 1 warnings (1 NOLINT)
```

`NOLINT` wycisza tylko swoją linię (tu `x = 5`), więc martwy zapis w linii 2 nadal jest zgłoszony. Zawsze
podawaj nazwę kontroli i uzasadnienie; `NOLINTNEXTLINE(…)` działa na następną linię.

## Kolejność wdrażania kontroli w starym kodzie

1. `clang-analyzer-*`, `bugprone-*` — realne błędy; od razu w `WarningsAsErrors`.
2. `cert-*`, `concurrency-*` — bezpieczeństwo i wątki.
3. `performance-*`.
4. `modernize-*`, `readability-*` — styl, dużo zmian; z `--fix` w osobnych commitach.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `fatal error: 'x.h' file not found` | brak bazy kompilacji albo zły `-p` | `bear -- make`, CMake z eksportem, `-p katalog` |
| tysiące ostrzeżeń z `/usr/include` | brak `-*` na początku `Checks` | `Checks: '-*,…'`, `HeaderFilterRegex` |
| CI przepuszcza błędy | ostrzeżenia dają kod 0 | `WarningsAsErrors` dla wyczyszczonych grup |
| `--fix` zepsuł kompilację | kontrola bez jednoznacznej poprawki | `--fix` tylko dla wybranych kontroli, potem build i testy |
| analiza całego projektu trwa długo | jeden proces | `run-clang-tidy -j 4`, w CI tylko zmienione pliki |

## Pliki paczki

- `scripts/projekt-probny.sh` — projekt C z Makefile i trzema celowymi błędami.
- `assets/clang-tidy.yaml` — wzorzec `.clang-tidy` (kontrola na błędach, filtr nagłówków projektu); skopiuj jako `.clang-tidy`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `clang-tidy` · danaco-id-0667 · plik `SKILL.md`
