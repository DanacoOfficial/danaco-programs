---
name: make
description: "GNU Make 4.4.1 buduje przyrostowo według reguł cel, wymagania i przepis z Makefile: wykonuje tylko to, co jest starsze od swoich wymagań, równolegle (-j), z podglądem (-n), sprawdzeniem aktualności (-q) i wyjaśnieniem przyczyn (--trace); reguły wzorcowe, zmienne automatyczne, .PHONY, .DELETE_ON_ERROR, wymagania tylko kolejności. Używaj zawsze, gdy repozytorium ma Makefile, przy ./configure && make, przy potokach plik z pliku (konwersje, eksporty) i gdy pada „make nic nie robi”, „missing separator”, „dlaczego się przebudowuje”. Projekt CMake buduje cmake z ninja, zadania bez plików wynikowych just."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0779
  program: make
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.4.1"
---

# make

Czyta reguły `cel: wymagania` z przepisem (polecenia powłoki wcięte tabulatorem) i porównuje czasy
modyfikacji plików: przepis wykonuje się tylko wtedy, gdy cel nie istnieje albo jest starszy od
któregoś wymagania. Działa dla każdego potoku „plik z pliku”, nie tylko kompilacji.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `make` → `/usr/bin/make` |
| wersja | `GNU Make 4.4.1` |
| komunikaty | po polsku przy `LANG=pl_PL` („brakujący separator”); do parsowania ustaw `LC_ALL=C` |
| jobserver | domyślnie FIFO — `+ninja` i zagnieżdżone `make` dzielą pulę `-j` |

Kiedy co innego: projekt z `CMakeLists.txt` — `cmake` (+ `ninja`); gotowy `build.ninja` — `ninja`;
Qt z `.pro` — `qmake6` (generuje Makefile dla make); zadania bez plików wynikowych (lint, wdrożenie) —
`just`; ciąg poleceń bez przyrostowości — skrypt bash; Rust, Go, Node — ich własne narzędzia.

## Zasady pracy

1. Przepis wcina się tabulatorem. Generując Makefile z kodu, pisz `\t` jawnie albo ustaw
   `.RECIPEPREFIX := >`.
2. Każda linia przepisu to osobna powłoka: `cd` i zmienne nie przechodzą do następnej linii — łącz
   `&&` z `\` albo użyj `.ONESHELL:`.
3. Nagłówek każdego nowego Makefile: `SHELL := /bin/bash`, `.SHELLFLAGS := -euo pipefail -c`
   (błąd w potoku przerywa przepis), `.DELETE_ON_ERROR:` (brak połowicznych plików po błędzie),
   `.DEFAULT_GOAL := help`.
4. Cele, które nie są plikami (`clean`, `test`, `all`), deklaruj w `.PHONY`, inaczej plik o tej nazwie
   wyłączy cel.
5. Katalog wyników dodawaj jako wymaganie tylko kolejności (`| build`) — zmiana czasu katalogu nie
   wymusi wtedy przebudowy wszystkiego.
6. Na współdzielonym serwerze `-j 8`, nie gołe `-j`; z `--output-sync=target` wyjście celów się nie
   przeplata.
7. Przed uruchomieniem cudzego Makefile obejrzyj polecenia: `make -n`.

## Przepisy

Przepisy kopiują `assets/projekt/` (Makefile wzorcowy z celami `help`, `wszystko`, `test`, `czysc`
i trzy pliki C).

### Cel domyślny help, budowa i test

```bash przepis
make --version | head -1
cp -r "$SKILL_DIR/assets/projekt" . && cd projekt
make
make -j4 wszystko > /dev/null && make test
LC_ALL=C make wszystko
# oczekiwane: GNU Make 4.4.1
# oczekiwane: wszystko   kompilacja programu
# oczekiwane: test-ok
# oczekiwane: Nothing to be done for 'wszystko'.
```

### Przyrostowość, `-q` i `--trace`

```bash przepis
cp -r "$SKILL_DIR/assets/projekt" . && cd projekt
make wszystko > /dev/null
make -q wszystko && echo aktualne
touch src/licz.c
make -q wszystko || echo "do-zrobienia=$?"
LC_ALL=C make --trace wszystko > slad.txt 2>&1
grep -o "update target 'build/licz.o' due to: src/licz.c" slad.txt
grep -c '^cc ' slad.txt
# oczekiwane: aktualne
# oczekiwane: do-zrobienia=1
# oczekiwane: update target 'build/licz.o' due to: src/licz.c
# oczekiwane: 2
```

Po zmianie `licz.c` kompiluje się tylko `licz.o` i linkuje program (2 polecenia), `main.o` zostaje.
`make -q` (kod 0 lub 1, nic nie wykonuje) przydaje się w CI i przed kosztowną operacją.

### Pułapki `.PHONY` i osobnych powłok

```bash przepis
printf 'clean:\n\t@echo sprzatam\n' > M1
touch clean
LC_ALL=C make -f M1 clean
printf '.PHONY: clean\nclean:\n\t@echo sprzatam\n' > M2
make -f M2 clean
printf 'a:\n\t@cd /tmp\n\t@pwd\nb:\n\t@cd /tmp && pwd\n' > M3
make -s -f M3 a | grep -c '^/tmp$' || true
make -s -f M3 b
# oczekiwane: 'clean' is up to date.
# oczekiwane: sprzatam
# oczekiwane: 0
# oczekiwane: /tmp
```

### Brak połowicznego pliku po błędzie

```bash przepis
printf '.DELETE_ON_ERROR:\nwynik.txt:\n\techo czesc > $@\n\tfalse\n' > M
LC_ALL=C make -f M > log.txt 2>&1 || echo "kod=$?"
grep -o "Deleting file 'wynik.txt'" log.txt
test -e wynik.txt || echo brak-pliku
# oczekiwane: kod=2
# oczekiwane: Deleting file 'wynik.txt'
# oczekiwane: brak-pliku
```

Bez `.DELETE_ON_ERROR` plik z „częścią danych” zostaje, a następne `make` uzna go za aktualny.

### Tabulator i równoległość

```bash przepis
printf 'a:\n    echo spacje\n' > M1
LC_ALL=C make -f M1 2>&1 | grep -o 'missing separator' || true
printf '.RECIPEPREFIX := >\na:\n> @echo z-prefiksem\n' > M2 && make -f M2
printf 'all: a b c\na b c:\n\t@sleep 1\n.PHONY: all a b c\n' > M3
start=$(date +%s); make -s -j3 -f M3; echo "sekund=$(( $(date +%s) - start ))"
# oczekiwane: missing separator
# oczekiwane: z-prefiksem
# oczekiwane: sekund=1
```

## Elementy Makefile

| Element | Znaczenie |
|---|---|
| `$@`, `$<`, `$^` | cel, pierwsze wymaganie, wszystkie wymagania |
| `%.o: %.c` | reguła wzorcowa dla całej klasy plików |
| `:=` / `=` | rozwinięcie raz przy parsowaniu / przy każdym użyciu (ważne dla `$(shell …)`) |
| `?=` | wartość domyślna, gdy zmienna nie przyszła ze środowiska ani z wiersza poleceń |
| `$(wildcard src/*.c)`, `$(patsubst src/%.c,build/%.o,…)` | listy plików bez wypisywania ręcznego |
| `cel: wymagania \| katalog` | wymaganie tylko kolejności |
| `export ZMIENNA := …` | zmienna w środowisku poleceń; `$$` w przepisie to `$` dla powłoki |
| `-C katalog`, `-f plik` | inny katalog roboczy, inny plik reguł |
| `make V=1`, `CC=clang make` | zmienne z wiersza poleceń i środowiska nadpisują `?=` |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `missing separator` / `brakujący separator` | spacje zamiast tabulatora | tabulator albo `.RECIPEPREFIX` |
| `'clean' is up to date` | plik o nazwie celu, brak `.PHONY` | `.PHONY: clean` |
| `cd` „nie działa” | osobna powłoka na linię | `cd x && polecenie` |
| błąd pierwszego polecenia w potoku przechodzi | domyślne `sh -c` | `.SHELLFLAGS := -euo pipefail -c` |
| wszystko przebudowuje się po każdym pliku w `build/` | katalog jako zwykłe wymaganie | `\| build` |
| przeplatające się komunikaty przy `-j` | równoległe cele | `--output-sync=target` albo powtórka bez `-j` |
| parsowanie komunikatów nie działa | polskie komunikaty | `LC_ALL=C make …` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/projekt/Makefile` | gdy piszesz nowy Makefile: bezpieczna powłoka, `help` z komentarzy `##`, reguła wzorcowa, katalog tylko kolejności, `test`, `czysc` |
| `assets/projekt/src/licz.h`, `assets/projekt/src/licz.c`, `assets/projekt/src/main.c` | źródła projektu wzorcowego do prób przyrostowości |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `make` · danaco-id-0779 · plik `SKILL.md`
