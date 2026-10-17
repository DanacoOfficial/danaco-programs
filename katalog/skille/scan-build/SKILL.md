---
name: scan-build
description: "Analizuje całą budowę C i C++ analizatorem Clang Static Analyzer (scan-build 21): opakowuje make, cmake --build albo skrypt, podmienia kompilator przez CC i CXX i śledzi ścieżki wykonania między funkcjami (zmienne niezainicjalizowane, wycieki, double free, use-after-free, dereferencje null); raport HTML ze ścieżką błędu krok po kroku, --status-bugs dla CI, włączanie i wyłączanie kontroli. Używaj zawsze, gdy trzeba głęboko przeanalizować projekt C/C++ budowany przez make, dać recenzentowi raport HTML ścieżki błędu albo gdy scan-build zgłasza No bugs found i trzeba sprawdzić, czy w ogóle coś analizował."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0866
  program: scan-build
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.1.8"
---

# scan-build — Clang Static Analyzer dla całej budowy

scan-build ustawia `CC` i `CXX` na swoje opakowania (`ccc-analyzer`), uruchamia budowę i dla każdej kompilacji
dodatkowo analizuje plik. Analizuje więc dokładnie to, co budowa kompiluje — ani mniej, ani więcej.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `scan-build` → `/danaco-nexus/danaco-programs/bin/scan-build`; analizator `…/clang-llvm/program/usr/lib/llvm-21/bin/clang` |
| aliasy | `scan-build-21`, `scan-build-py`, `analyze-build`, `intercept-build`, `scan-view` (wszystkie z sufiksem `-21`) |
| kody wyjścia | 0 także przy znaleziskach; **`--status-bugs` daje 1**, gdy są błędy |
| raport | `-o katalog` → `katalog/<data>-<pid>-1/index.html` i `report-*.html`; pusty katalog jest usuwany |

## Kiedy scan-build, a kiedy inny program

| Zadanie | Program |
|---|---|
| analiza ścieżek całej budowy, raport HTML dla człowieka | **scan-build** |
| te same kontrole plik po pliku z bazy kompilacji, `--fix` | `clang-tidy` (`clang-analyzer-*`) |
| analiza bez budowania | `cppcheck` |
| błędy w czasie działania | `clang -fsanitize=address`, `valgrind` |

## Przepisy

Skrypt `scripts/projekt-probny.sh` zakłada projekt C z Makefile używającym `$(CC)` i trzema celowymi błędami.

### Analiza budowy i kontrola

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
scan-build -o raport --status-bugs make > wynik.txt 2>&1 || echo "kod=$?"
grep -E 'warning:|bugs found' wynik.txt
ls raport/*/index.html | wc -l
# oczekiwane: kod=1
# oczekiwane: main.c:8:11: warning: The left operand of '==' is a garbage value [core.UndefinedBinaryOperatorResult]
# oczekiwane: main.c:17:2: warning: Potential leak of memory pointed to by 'k' [unix.Malloc]
# oczekiwane: scan-build: 2 bugs found.
# oczekiwane: 1
```

Raport HTML pokazuje ścieżkę: „Assuming tryb is <= 0 → x declared without initial value → …”. Dla agenta
wystarczają linie `warning:` z wyjścia; HTML jest dla recenzenta.

### „No bugs found”, bo nic nie zostało skompilowane

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
make > /dev/null
scan-build -o raport make 2>&1 | tail -1
make clean > /dev/null && scan-build -o raport make 2>&1 | tail -2 | head -1
# oczekiwane: scan-build: No bugs found.
# oczekiwane: scan-build: 2 bugs found.
```

Zbudowany projekt nie kompiluje niczego, więc nie ma czego analizować. Zawsze `make clean` przed scan-build
i sprawdzaj w logu, czy były polecenia kompilacji.

### Kompilator wpisany na sztywno w Makefile

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
sed -i 's/\$(CC)/gcc/g' Makefile
scan-build -o raport make 2>&1 | tail -1
# oczekiwane: scan-build: No bugs found.
```

scan-build przechwytuje kompilator przez zmienne `CC` i `CXX`. Reguła z wpisanym `gcc` omija analizę bez
żadnego ostrzeżenia — w Makefile używaj `$(CC)`, w CMake konfiguruj od zera pod `scan-build cmake …`.

### Dodatkowe kontrole

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
scan-build -enable-checker security.insecureAPI.strcpy -o raport make 2>&1 | grep -c 'warning:'
scan-build -h 2>&1 | grep -E '^ \+ unix.Malloc ' | cut -c1-20
# oczekiwane: 3
# oczekiwane:  + unix.Malloc
```

`scan-build -h` wypisuje kontrole; `+` oznacza włączone domyślnie. `-enable-checker` i `-disable-checker`
przyjmują nazwy z tej listy; nazwy spoza wersji (np. stare `alpha.*`) kończą budowę błędem
`no analyzer checkers or packages are associated with`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No bugs found`, katalog raportu znika | budowa nic nie skompilowała | `make clean`; `--keep-empty` zostawia pusty raport |
| `No bugs found` mimo błędów | `gcc` na sztywno w Makefile | `$(CC)` w regułach |
| CI przechodzi mimo błędów | kod 0 bez `--status-bugs` | `--status-bugs` |
| analiza trwa długo | analiza każdej jednostki na ścieżkach | `make -j4` pod scan-build, analiza tylko zmienionych modułów |
| raport niedostępny bez przeglądarki | `scan-view` uruchamia serwer HTTP | czytaj linie `warning:` albo `report-*.html` |

## Pliki paczki

- `scripts/projekt-probny.sh` — projekt C z Makefile (`$(CC)`) i trzema celowymi błędami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scan-build` · danaco-id-0866 · plik `SKILL.md`
