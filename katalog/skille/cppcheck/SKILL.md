---
name: cppcheck
description: "Analizuje statycznie kod C i C++ bez kompilacji (Cppcheck 2.19.0): wycieki pamięci, przepełnienia tablic, zmienne niezainicjalizowane, dereferencje null, brak sprawdzenia wyniku malloc, problemy przenośności i wydajności; działa na katalogu albo na compile_commands.json, ma własny szablon wyniku, XML, wyjątki w kodzie i kod wyjścia dla CI. Używaj zawsze przy szybkim przeglądzie kodu C/C++ bez budowania, jako drugiego, niezależnego analizatora obok clang-tidy, przy wyciekach i przepełnieniach bufora w C oraz w kontroli CI. Dodatek MISRA na tym serwerze nie działa."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0676
  program: cppcheck
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.19.0"
---

# cppcheck — analiza statyczna C i C++ bez kompilacji

cppcheck ma własny parser i własne heurystyki, więc łapie inne rzeczy niż analizatory oparte na Clangu: na
projekcie próbnym znalazł brak sprawdzenia `malloc` (`nullPointerOutOfMemory`), którego clang-tidy nie zgłosił.
Nie potrzebuje kompilującego się projektu, co przydaje się przy obcym kodzie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cppcheck` → `/usr/bin/cppcheck` (pakiet systemowy); `Cppcheck 2.19.0` |
| kody wyjścia | **0 także przy znaleziskach**; `--error-exitcode=1` daje 1, gdy coś zgłoszono |
| dodatki | katalogu `addons` (MISRA, CERT, naming) brak — `--addon=misra` nic nie zgłasza; zgodność MISRA sprawdzaj innym narzędziem |

## Kiedy cppcheck, a kiedy inny program

| Zadanie | Program |
|---|---|
| szybki przegląd bez budowania, drugi silnik | **cppcheck** |
| kontrole z flagami projektu, `--fix`, modernizacja C++ | `clang-tidy` |
| ścieżka błędu w raporcie HTML | `scan-build` |
| błędy pamięci w czasie działania | `clang -fsanitize=address`, `valgrind` |

## Opcje

| Opcja | Działanie |
|---|---|
| `--enable=warning,performance,portability` | poza błędami także ostrzeżenia, wydajność, przenośność (domyślnie tylko `error`) |
| `--enable=all` | dodatkowo `style` i `information` — przy porządkach, za głośne jako kontrola |
| `--suppress=missingIncludeSystem` | bez informacji o nagłówkach systemowych |
| `--project=compile_commands.json` | pliki, `-I` i `-D` z bazy kompilacji |
| `--error-exitcode=1` | kod 1 przy zgłoszeniach (CI) |
| `--inline-suppr` | honoruje komentarze `// cppcheck-suppress id` |
| `--template='{file}:{line}:{severity}:{id}'` | własny format wiersza |
| `--xml` | raport XML (na stderr) |
| `-j 4`, `-q` | równolegle; tylko zgłoszenia |
| `--errorlist` | lista identyfikatorów kontroli |

## Przepisy

Skrypt `scripts/projekt-probny.sh` zakłada projekt C z trzema celowymi błędami.

### Przegląd i kod wyjścia

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
cppcheck -q --enable=warning,performance,portability --template='{file}:{line}:{severity}:{id}' main.c 2> wynik.txt
echo "kod=$?"
sort -u wynik.txt
cppcheck -q --enable=warning --error-exitcode=1 main.c 2>/dev/null || echo "kontrola: kod=$?"
# oczekiwane: kod=0
# oczekiwane: main.c:17:error:memleak
# oczekiwane: main.c:13:warning:nullPointerOutOfMemory
# oczekiwane: main.c:8:warning:uninitvar
# oczekiwane: kontrola: kod=1
```

Wynik idzie na stderr. Bez `--error-exitcode` CI nie zauważy zgłoszeń.

### Projekt z bazy kompilacji i styl

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
bear -- make > /dev/null
cppcheck -q --enable=warning --project=compile_commands.json 2>&1 | grep -oE '\[(memleak|uninitvar)\]' | sort -u
cppcheck -q --enable=all --suppress=missingIncludeSystem main.c 2>&1 | grep -o '\[staticFunction\]'
# oczekiwane: [memleak]
# oczekiwane: [uninitvar]
# oczekiwane: [staticFunction]
```

`--enable=all` dokłada sugestie stylu (`staticFunction`: funkcja `sprawdz` mogłaby być `static`).

### Wyjątek w kodzie i XML

```bash przepis
printf 'int a[3];\nvoid f(void) {\n  // cppcheck-suppress arrayIndexOutOfBounds\n  a[3] = 1;\n  a[4] = 2;\n}\n' > s.c
cppcheck -q --inline-suppr s.c 2>&1 | grep -o "s.c:5:[0-9]*: error: Array 'a\[3\]' accessed at index 4"
cppcheck -q --xml s.c 2> raport.xml; grep -c '<error id="arrayIndexOutOfBounds"' raport.xml
# oczekiwane: s.c:5:4: error: Array 'a[3]' accessed at index 4
# oczekiwane: 2
```

Komentarz `// cppcheck-suppress id` nad linią działa tylko z `--inline-suppr` i wycisza tylko tę linię.
XML (`--xml`, wersja 2) czytają systemy CI i `cppcheck-htmlreport`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| CI przechodzi mimo błędów | kod wyjścia 0 | `--error-exitcode=1` |
| tylko błędy, brak ostrzeżeń | domyślnie `--enable` pusty | `--enable=warning,performance,portability` |
| zalew `missingIncludeSystem` | nagłówki systemowe nieznane | `--suppress=missingIncludeSystem` albo `--project` |
| fałszywe alarmy w makrach | brak `-D` z budowy | `--project=compile_commands.json` |
| `--addon=misra` nic nie zgłasza | brak katalogu dodatków na serwerze | inny analizator MISRA |
| wynik pusty w potoku | zgłoszenia idą na stderr | `2>&1` |

## Pliki paczki

- `scripts/projekt-probny.sh` — projekt C z Makefile i trzema celowymi błędami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cppcheck` · danaco-id-0676 · plik `SKILL.md`
