---
name: infer
description: "Międzyproceduralna analiza statyczna C, C++, Objective-C i Javy (Meta Infer 1.3): dereferencje null przez granice funkcji, wycieki pamięci i zasobów, przepełnienia buforów (--bufferoverrun), wyścigi danych w klasach Javy (RacerD), zakleszczenia (starvation). Przechwytuje kompilację (infer run -- clang, javac, make, mvn, gradle), zapisuje report.json, a infer reportdiff pokazuje tylko nowe błędy. Używaj zawsze, gdy pada „infer”, „znajdź null i wycieki w C albo Javie”, „analiza statyczna przed wydaniem”, „czy ta zmiana wprowadza nowe błędy”, „wyścigi w klasie Javy”, „przepełnienie tablicy w C”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/infer); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0732
  program: infer
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.3.0"
---

# infer — błędy wykonania znajdowane statycznie

Infer przechwytuje kompilację projektu i analizuje ścieżki wykonania między funkcjami: skąd przyszła
wartość `null`, który zasób nie został zamknięty na którejś ścieżce, czy indeks może wyjść poza
tablicę. Zgłasza tylko to, co umie udowodnić — brak zgłoszeń nie dowodzi poprawności.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `infer` → nakładka `bin/infer` → `kod/infer/program/bin/infer` |
| wersja | Infer v1.3.0 |
| kompilatory | `clang` (C/C++), `javac` (JDK 21), także `make`, `mvn`, `gradle` i baza `compile_commands.json` |
| wyniki | katalog `infer-out/` (`report.json`, `report.txt`); inny katalog: `-o KATALOG` |
| czas | C: ok. 2 s na plik, Java: ok. 15 s (start analizatora Javy) |

Domyślnie włączone analizatory: `pulse` (null, wycieki), `racerd` (wyścigi), `starvation`
(zakleszczenia), `liveness`. Pełna lista z informacją o C i Javie: `infer help --list-checkers`.

**Kod wyjścia `infer run` jest 0 także przy zgłoszeniach.** Do kontroli w CI dodaj `--fail-on-issue`
(kod 2, gdy są zgłoszenia) albo czytaj `report.json`.

## Przepisy

### C: null i wyciek przez dwie funkcje

```bash przepis
cp "$SKILL_DIR/assets/wpis.c" k.c
infer run --no-progress-bar -j 4 -- clang -c k.c > wynik.txt 2>&1
tail -3 wynik.txt
# oczekiwane: Null Dereference(NULLPTR_DEREFERENCE): 2
# oczekiwane: Memory Leak(MEMORY_LEAK_C): 1
```

`assets/wpis.c`: `malloc` i `strdup` bez sprawdzenia (`w` i `w->nazwa` mogą być `NULL`) oraz wyciek
struktury w `policz` — wykryty, choć alokacja jest w innej funkcji.

### Raport JSON i kontrola --fail-on-issue

```bash przepis
printf '#include <stdlib.h>\nint f(void) {\n  int *p = malloc(4);\n  return 1;\n}\n' > w.c
infer run --no-progress-bar --fail-on-issue -- clang -c w.c > /dev/null 2>&1 || echo "kod=$?"
python3 -c "
import json
for i in json.load(open('infer-out/report.json')):
    print(i['bug_type'], i['file'], i['line'], i['severity'])"
# oczekiwane: kod=2
# oczekiwane: MEMORY_LEAK_C w.c
```

Pola zgłoszenia: `bug_type`, `severity` (`ERROR`, `WARNING`), `file`, `line`, `qualifier` (opis),
`bug_trace` (kroki ścieżki od źródła wartości do użycia). `infer explore` pokazuje ślady w terminalu.

### Tylko nowe błędy: reportdiff

```bash przepis
printf '#include <stdlib.h>\nint f(void) {\n  char *p = malloc(4);\n  return p != 0;\n}\n' > w.c
infer run --no-progress-bar -o przed -- clang -c w.c > /dev/null 2>&1
printf '#include <stdlib.h>\nint f(void) {\n  char *p = malloc(4);\n  free(p);\n  return *(int *) 0;\n}\n' > w.c
infer run --no-progress-bar -o po -- clang -c w.c > /dev/null 2>&1
infer reportdiff --report-current po/report.json --report-previous przed/report.json -o po
for r in fixed introduced; do
  python3 -c "import json,sys; print(sys.argv[1], sorted({i['bug_type'] for i in json.load(open('po/differential/'+sys.argv[1]+'.json'))}))" "$r"
done
# oczekiwane: fixed ['MEMORY_LEAK_C']
# oczekiwane: introduced ['NULLPTR_DEREFERENCE']
```

W CI na PR kontrolą jest pusty `introduced.json`: stary dług (`preexisting`) nie blokuje pracy, a
naprawy widać w `fixed`. Raport „przed” zbuduj z gałęzi głównej.

### Java: null z Map.get i wyścig danych

```bash przepis
# limit: 300
cp "$SKILL_DIR/assets/Konto.java" .
infer run --no-progress-bar -j 4 -- javac -d klasy Konto.java > wynik.txt 2>&1
grep -o 'NULLPTR_DEREFERENCE\|THREAD_SAFETY_VIOLATION' wynik.txt | sort -u
# oczekiwane: NULLPTR_DEREFERENCE
# oczekiwane: THREAD_SAFETY_VIOLATION
```

RacerD ocenia tylko klasy, które wyglądają na wielowątkowe (`synchronized`, `@ThreadSafe`) — klasę
współdzieloną bez blokad oznacz `@ThreadSafe`, żeby ją objął.

## Projekty

| Budowa | Wywołanie |
|---|---|
| Make | `make clean && infer run -- make -j4` |
| Maven | `infer run -- mvn clean compile` |
| Gradle | `infer run -- ./gradlew clean build` |
| CMake, Bear | `infer run --compilation-database build/compile_commands.json` |
| przepełnienia | dodaj `--bufferoverrun` (np. `i <= n` po tablicy dało `BUFFER_OVERRUN_L2`) |

Infer analizuje tylko pliki faktycznie skompilowane w przechwyconej budowie — stąd zawsze `clean`.

## Pułapki

- **„No issues found” po budowie przyrostowej** — `make` nic nie skompilował; najpierw `clean`.
- **Kolejne `infer run` nadpisuje `infer-out/`** — porównania trzymaj w osobnych katalogach `-o`.
- **Jedno zgłoszenie na ścieżkę**: po naprawie analizuj ponownie, mogą wyjść kolejne błędy.
- **`liveness` (`DEAD_STORE`) działa tylko dla C/C++** — w Javie nieużytych zmiennych nie zgłosi;
  do tego `javac -Xlint`, PMD. W C martwe przypisanie wskaźnika z `malloc` daje i `DEAD_STORE`, i wyciek.
- **Duży projekt C++** zużywa dużo pamięci i czasu — ogranicz `-j` (na serwerze najwyżej 4) i zakres
  (`--compilation-database` z wybranymi plikami).
- **Fałszywy alarm** z niezmiennika niewidocznego dla analizy usuwaj jawnym sprawdzeniem albo adnotacją
  `@Nullable`/`@NonNull`, nie wyłączaniem całego typu błędu.

## Kiedy nie infer

- styl i dobre praktyki Javy — `checkstyle`, `pmd`; bajtkod bez źródeł — `spotbugs`;
- C/C++: ostrzeżenia i konwencje — `clang-tidy`, `cppcheck`; błąd na żywym programie — sanitizery
  `clang -fsanitize=address,undefined`;
- reguły bezpieczeństwa w wielu językach — `semgrep`; Kotlin — `detekt`.

## Pliki paczki

- `assets/wpis.c` — dwie funkcje C z `NULL` z `malloc` i wyciekiem; do próby analizy międzyproceduralnej.
- `assets/Konto.java` — klasa z `Map.get(...).length()` i niesynchronizowanym zapisem pola; do próby
  analizy Javy (Pulse i RacerD).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `infer` · danaco-id-0732 · plik `SKILL.md`
