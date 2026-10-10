---
name: bear
description: "Tworzy bazę poleceń kompilacji compile_commands.json z dowolnej budowy C i C++ (Bear 3.1.6): przechwytuje wywołania kompilatora podczas make, autotools albo własnego skryptu i zapisuje pliki, flagi, katalogi; --append dopisuje kolejne budowy, --output zmienia nazwę pliku. Używaj zawsze, gdy clangd, clang-tidy, cppcheck --project albo CodeQL nie znają flag projektu z Makefile, gdy pojawia się fatal error: plik.h file not found w analizatorze lub edytorze, i przy starym repozytorium C/C++ bez CMake. W projekcie CMake wystarczy -DCMAKE_EXPORT_COMPILE_COMMANDS=ON."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0640
  program: bear
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.1.6"
---

# bear — compile_commands.json z dowolnej budowy

Narzędzia oparte na Clangu (clangd, clang-tidy) analizują plik tak, jak go skompilował projekt: z tymi samymi
`-I`, `-D` i standardem. Bez bazy poleceń zgadują flagi i zgłaszają fałszywe błędy nagłówków. bear obserwuje
budowę i zapisuje, co naprawdę zostało skompilowane.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `bear` → `/danaco-nexus/danaco-programs/bin/bear`; `bear --version` → `bear 3.1.6` |
| mechanizm | biblioteka wstępnie ładowana (`libexec.so`), w razie potrzeby `--force-wrapper` |
| nakładka clang | wpis ma kompilator `/danaco-nexus/danaco-programs/bin/clang`; wewnętrzne `clang -cc1` nie trafia do bazy (sprawdzone) |

## Kiedy bear, a kiedy inny sposób

| Budowa | Źródło `compile_commands.json` |
|---|---|
| make, autotools, skrypt | **bear** |
| CMake | `cmake -DCMAKE_EXPORT_COMPILE_COMMANDS=ON` |
| Meson | `build/compile_commands.json` powstaje sam |
| Ninja z gotowym `build.ninja` | `ninja -t compdb` |

## Przepisy

Skrypt `scripts/projekt-probny.sh` zakłada projekt C z Makefile używającym `$(CC)`.

### Baza z budowy make

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
bear -- make CC=clang > /dev/null
jq length compile_commands.json
jq -r '.[0] | .file, (.arguments | join(" "))' compile_commands.json | sed "s|$PWD/||"
# oczekiwane: 1
# oczekiwane: main.c
# oczekiwane: /danaco-nexus/danaco-programs/bin/clang -O0 -g -c -o main.o main.c
```

Zapisywane są tylko kompilacje (`-c`), nie linkowanie. Ścieżki są bezwzględne — `compile_commands.json`
dopisz do `.gitignore` i generuj w każdym środowisku.

### Pusta baza po wcześniejszej budowie

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
make > /dev/null
bear -- make > /dev/null
jq length compile_commands.json
make clean > /dev/null && bear -- make > /dev/null && jq length compile_commands.json
# oczekiwane: 0
# oczekiwane: 1
```

bear widzi tylko to, co budowa faktycznie uruchomiła. Zbudowany projekt daje pustą tablicę — zawsze najpierw
`make clean`.

### Dopisanie kolejnej budowy i inna nazwa pliku

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
bear -- make > /dev/null
printf 'int f(void) { return 1; }\n' > dodatek.c
bear --append -- cc -c dodatek.c
jq -r '.[].file' compile_commands.json | sed "s|$PWD/||" | sort | tr '\n' ' '; echo
bear --output inny.json -- cc -c dodatek.c && jq length inny.json
# oczekiwane: dodatek.c main.c
# oczekiwane: 1
```

Bez `--append` każde uruchomienie nadpisuje plik — przy budowie w kilku krokach (biblioteka, program, testy)
dodawaj `--append` do kolejnych.

### Baza dla analizatora

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
bear -- make CC=clang > /dev/null
clang-tidy -p . --checks='-*,clang-analyzer-*' main.c 2>/dev/null | grep -o 'clang-analyzer-unix.Malloc' | head -1
# oczekiwane: clang-analyzer-unix.Malloc
```

Ten sam plik czytają `clangd --compile-commands-dir=.`, `cppcheck --project=compile_commands.json` i
`run-clang-tidy -p .`.

## Pliki paczki

- `scripts/projekt-probny.sh` — projekt C z Makefile i trzema celowymi błędami do prób analizatorów.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `[]` w `compile_commands.json` | budowa nic nie kompilowała | `make clean`, potem `bear -- make` |
| brak części plików | kolejne kroki budowy nadpisały plik | `--append` |
| brak wpisów przy statycznie zlinkowanym kompilatorze albo `setuid` | biblioteka wstępnie ładowana nie działa | `--force-wrapper` |
| analizator nadal nie widzi nagłówków | baza z innej konfiguracji (inne `-D`, katalog budowy) | wygeneruj ponownie po zmianie konfiguracji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bear` · danaco-id-0640 · plik `SKILL.md`
